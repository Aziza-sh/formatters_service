import subprocess
from typing import Tuple, Optional


def format_objc_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        result = subprocess.run(
            ["clang-format"], input=source.encode(), capture_output=True, check=True
        )
        return result.stdout.decode(), None
    except subprocess.CalledProcessError as e:
        return None, f"Objective-C formatting error: {e}"
    except FileNotFoundError:
        return None, "clang-format tool not found"
