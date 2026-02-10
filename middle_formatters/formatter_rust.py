import subprocess
from typing import Tuple, Optional


def format_rust_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        result = subprocess.run(
            ["rustfmt", "--emit", "stdout"],
            input=source.encode(),
            capture_output=True,
            check=True,
        )
        return result.stdout.decode(), None
    except subprocess.CalledProcessError as e:
        return None, f"Rust formatting error: {e}"
    except FileNotFoundError:
        return None, "rustfmt tool not found"
