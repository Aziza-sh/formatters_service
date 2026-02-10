import subprocess
from typing import Tuple, Optional


def format_cli_code(source: str) -> Tuple[Optional[str], Optional[str]]:

    try:
        result = subprocess.run(
            ["shfmt"], input=source.encode("utf-8"), capture_output=True, check=False
        )

        if result.returncode != 0:
            return (
                None,
                f"CLI formatting error: {result.stderr.decode('utf-8').strip()}",
            )

        return result.stdout.decode("utf-8"), None

    except FileNotFoundError:
        return None, "shfmt tool not found"
    except Exception as e:
        return None, f"CLI formatter execution error: {e}"
