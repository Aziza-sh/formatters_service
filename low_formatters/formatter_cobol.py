import subprocess
from typing import Tuple, Optional


def format_cobol_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        result = subprocess.run(
            ["cobolfmt"], input=source.encode(), capture_output=True, check=True
        )
        return result.stdout.decode(), None
    except subprocess.CalledProcessError as e:
        return None, f"COBOL formatting error: {e}"
    except FileNotFoundError:
        return None, "cobolfmt tool not found"
