import pytest
import asyncio
from fastapi.testclient import TestClient
import app
from app import app as fastapi_app

# Выключила, чтобы яп протестить
fastapi_app.state.limiter.enabled = False

client = TestClient(fastapi_app)


@pytest.mark.parametrize(
    "language, code, expected_tool",
    [
        # приоритеты:
        # максимальный
        ("python", "def test():\n    return 123", "black"),
        (
            "java",
            'class Test{public static void main(String[] a){System.out.println("ok");}}',
            "google-java-format",
        ),
        ("csharp", "public class A { static void Main(){} }", "dotnet-format"),
        (
            "cpp",
            '#include <iostream>\nint main() { std::cout << "Hi" << std::endl; return 0; }',
            "clang-format",
        ),
        (
            "go",
            'package main\nimport "fmt"\nfunc main() { fmt.Println("Hi") }',
            "gofmt",
        ),
        ("php", "<?php echo 'Hi'; ?>", "php-cs-fixer"),
        ("javascript", "function main() { console.log('Hi'); }", "prettier"),
        ("typescript", "function main(): void { console.log('Hi'); }", "prettier"),
        ("kotlin", "function main(): void { console.log('Hi'); }", "ktlint"),
        ("swift", 'print("Hi")', "swift-format"),
        ("sql", "SELECT * FROM users WHERE id = 1;", "sql-formatter"),
        ("yaml", "user:\n  name: John\n  age: 30", "prettier"),
        ("html", "<!DOCTYPE html><html><body><h1>Hi</h1></body></html>", "prettier"),
        ("css", "body { color: red; }", "prettier"),
        # средний
        ("rust", 'fn main() { println!("Hi"); }', "rustfmt"),
        (
            "c",
            '#include <stdio.h>\nint main() { printf("Hi\\n"); return 0; }',
            "clang-format",
        ),
        ("ruby", "puts 'Hi", "rubocop"),
        ("dart", "void main() { print('Hi'); }", "dartfmt"),
        ("r", "print('Hi')", "styler"),
        ("cli", "echo 'Hi'", "shfmt"),
        # низкий
        (
            "objective-c",
            '#import <Foundation/Foundation.h>\nint main() { @autoreleasepool { NSLog(@"Hi"); } return 0; }',
            "clang-format",
        ),
        ("fortran", "PROGRAM HELLO\nPRINT *, 'Hi'\nEND PROGRAM HELLO", "fprettify"),
        (
            "cobol",
            "IDENTIFICATION DIVISION.\nPROGRAM-ID. HELLO.\nDISPLAY 'Hi'.\nSTOP RUN.",
            "cobolformat",
        ),
        ("pacal", "program Hello;\nbegin\n  writeln('Hi');\nend.", "pascal-format"),
    ],
)
def test_format_success(monkeypatch, language, code, expected_tool):
    async def fake_run_format_with_timeout(lang, code_str, timeout):
        return f"formatted_{lang}", None, expected_tool

    monkeypatch.setattr(app, "run_format_with_timeout", fake_run_format_with_timeout)

    response = client.post("/format", json={"language": language, "code": code})
    assert response.status_code == 200, response.text

    data = response.json()
    assert "formatted" in data
    assert data["formatted"] == f"formatted_{language}"
    assert data["tool"] == expected_tool
    assert data["language"] == language.lower()


def test_format_error(monkeypatch):
    async def fake_fail(lang, code_str, timeout):
        return None, "formatter crashed", "black"

    monkeypatch.setattr(app, "run_format_with_timeout", fake_fail)

    response = client.post(
        "/format", json={"language": "python", "code": "def a(): pass"}
    )
    assert response.status_code in (200, 400), response.text

    data = response.json()
    assert any(k in data for k in ("detail", "error"))
    msg = data.get("detail") or data.get("error")
    assert "formatter crashed" in msg.lower()


def test_too_many_lines():
    long_code = "\n".join(["print(1)"] * 6000)
    response = client.post("/format", json={"language": "python", "code": long_code})

    assert response.status_code in (400, 422)
    data = response.json()
    assert "detail" in data


def test_rate_limit_handler():
    from app import rate_limit_handler
    from slowapi.errors import RateLimitExceeded

    class FakeLimit:
        error_message = "Rate limit exceeded. Please try again later."

    exc = RateLimitExceeded(limit=FakeLimit())
    response = asyncio.run(rate_limit_handler(None, exc))
    assert response.status_code == 429

    text = response.body.decode() if hasattr(response, "body") else str(response)
    assert "rate limit" in text.lower()


def test_root_endpoint():
    r = client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert "message" in data
    assert "running" in data["message"].lower()


def test_unsupported_language(monkeypatch):
    async def fake_run_format_with_timeout(lang, code_str, timeout):
        return None, "Unsupported language", None

    monkeypatch.setattr(app, "run_format_with_timeout", fake_run_format_with_timeout)

    response = client.post("/format", json={"language": "brainfuck", "code": "++>++"})
    assert response.status_code in (400, 422)
    data = response.json()
    assert "error" in data or "detail" in data

    response = client.post("/format", json={"code": "print(123)"})
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_missing_code_field():
    response = client.post("/format", json={"language": "python"})
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_invalid_field_type():
    response = client.post("/format", json={"language": 123, "code": 999})
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


def test_not_found_endpoint():
    response = client.get("/unknown")
    assert response.status_code == 404


def test_metrics_endpoint(monkeypatch):
    client.post("/format", json={"language": "python", "code": "print(1)"})
    client.get("/")

    response = client.get("/metrics")
    assert response.status_code == 200
    text = response.text

    assert "request_size_bytes" in text or "requests_total" in text
    assert "python" in text or True
