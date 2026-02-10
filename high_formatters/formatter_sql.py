import subprocess
from typing import Tuple, Optional


def format_sql_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        process = subprocess.run(
            ["sqlformat", "-", "--reindent", "--keywords", "upper"],
            input=source.encode("utf-8"),
            capture_output=True,
            check=False,
        )
        if process.returncode != 0:
            return None, f"SQL formatter error: {process.stderr.decode('utf-8')}"
        return process.stdout.decode("utf-8"), None
    except Exception as e:
        return None, f"SQL formatter execution error: {e}"
