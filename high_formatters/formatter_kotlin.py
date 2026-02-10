import subprocess
import tempfile
from typing import Tuple, Optional


def format_kotlin_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with tempfile.NamedTemporaryFile(mode="w+", suffix=".kt", delete=False) as tmp:
            tmp.write(source)
            tmp.flush()
            tmp_name = tmp.name

        process = subprocess.run(
            ["ktlint", "-F", tmp_name], capture_output=True, text=True
        )

        if process.returncode not in (0, 1):  # 1 = есть предупреждения, но не критично
            return None, f"Kotlin formatter error: {process.stderr}"

        with open(tmp_name, "r", encoding="utf-8") as f:
            formatted = f.read()

        return formatted, None

    except FileNotFoundError:
        return None, "ktlint tool not found"
    except Exception as e:
        return None, f"Kotlin formatter execution error: {e}"
