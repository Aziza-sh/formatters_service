import subprocess
from typing import Tuple, Optional


def format_fortran_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        result = subprocess.run(
            ["fprettify"], input=source.encode(), capture_output=True, check=True
        )
        return result.stdout.decode(), None
    except subprocess.CalledProcessError as e:
        return None, f"Fortran formatting error: {e}"
    except FileNotFoundError:
        return None, "fprettify tool not found"
