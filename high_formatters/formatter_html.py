import subprocess
from typing import Tuple, Optional


def format_html_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        process = subprocess.run(
            ["npx", "prettier", "--parser", "html"],
            input=source.encode("utf-8"),
            capture_output=True,
            check=False,
        )
        if process.returncode != 0:
            return None, f"HTML formatter error: {process.stderr.decode('utf-8')}"
        return process.stdout.decode("utf-8"), None
    except Exception as e:
        return None, f"HTML formatter execution error: {e}"
