import subprocess
import tempfile
import os
from typing import Tuple, Optional


def format_php_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".php") as tmp:
            tmp.write(source.encode("utf-8"))
            tmp_path = tmp.name

        process = subprocess.run(
            [
                "php-cs-fixer",
                "fix",
                "--using-cache=no",
                "--quiet",
                "--allow-risky=yes",
                tmp_path,
            ],
            capture_output=True,
            check=False,
        )

        if process.returncode != 0:
            error_msg = process.stderr.decode("utf-8").strip()
            return None, f"PHP formatter error: {error_msg}"

        with open(tmp_path, "r", encoding="utf-8") as f:
            formatted_code = f.read()

        return formatted_code, None

    except Exception as e:
        return None, f"PHP formatter execution error: {e}"

    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
