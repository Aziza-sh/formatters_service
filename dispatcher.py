import asyncio
from typing import Tuple, Optional

# Высокий приоритет
from high_formatters.formatter_python import format_python_code
from high_formatters.cpp_formatter import format_cpp_code
from high_formatters.csharp_formatter import format_csharp_code
from high_formatters.formatter_java import format_java_code
from high_formatters.formatter_go import format_go_code
from high_formatters.formatter_php import format_php_code
from high_formatters.formatter_js import format_js_code
from high_formatters.formatter_ts import format_ts_code
from high_formatters.formatter_kotlin import format_kotlin_code
from high_formatters.formatter_swift import format_swift_code
from high_formatters.formatter_sql import format_sql_code
from high_formatters.formatter_yaml import format_yaml_code
from high_formatters.formatter_html import format_html_code
from high_formatters.formatter_css import format_css_code

# Средний приоритет
from middle_formatters.formatter_c import format_c_code
from middle_formatters.formatter_cli import format_cli_code
from middle_formatters.formatter_dart import format_dart_code
from middle_formatters.formatter_r import format_r_code
from middle_formatters.formatter_ruby import format_ruby_code
from middle_formatters.formatter_rust import format_rust_code
from middle_formatters.formatter_1c import format_1c_code

# Низкий приоритет
from low_formatters.formatter_cobol import format_cobol_code
from low_formatters.formatter_fortran import format_fortran_code
from low_formatters.formatter_objective_c import format_objc_code


async def run_format_with_timeout(
    lang: str, code: str, timeout: int
) -> Tuple[Optional[str], Optional[str], str]:
    formatters = {
        # Высокий приоритет
        "python": (format_python_code, "black"),
        "cpp": (format_cpp_code, "clang-format"),
        "csharp": (format_csharp_code, "csharpier"),
        "java": (format_java_code, "google-java-format"),
        "go": (format_go_code, "gofmt"),
        "php": (format_php_code, "php-cs-fixer"),
        "javascript": (format_js_code, "prettier"),
        "typescript": (format_ts_code, "prettier"),
        "kotlin": (format_kotlin_code, "ktlint"),
        "swift": (format_swift_code, "swiftformat"),
        "sql": (format_sql_code, "sqlformat"),
        "yaml": (format_yaml_code, "prettier"),
        "html": (format_html_code, "prettier"),
        "css": (format_css_code, "prettier"),
        # Средний приоритет
        "c": (format_c_code, "clang-format"),
        "cli": (format_cli_code, "csharpier"),
        "dart": (format_dart_code, "dart format"),
        "r": (format_r_code, "styler"),
        "ruby": (format_ruby_code, "rubocop"),
        "rust": (format_rust_code, "rustfmt"),
        "1c": (format_1c_code, "1c formatter"),
        # Низкий приоритет
        "cobol": (format_cobol_code, "cobolfmt"),
        "fortran": (format_fortran_code, "fprettify"),
        "pascal": (format_fortran_code, "fprettify"),
        "objective-c": (format_objc_code, "clang-format"),
    }

    if lang not in formatters:
        return None, f"Unsupported language: {lang}", "none"

    formatter, tool = formatters[lang]

    try:
        return await asyncio.wait_for(_call(formatter, code, tool), timeout=timeout)
    except asyncio.TimeoutError:
        return None, "Formatting timed out", tool


async def _call(formatter, code: str, tool: str):
    formatted, error = formatter(code)
    return formatted, error, tool
