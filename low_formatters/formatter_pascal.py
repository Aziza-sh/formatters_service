import subprocess
from typing import Tuple, Optional
import tempfile
import os


def format_pascal_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pas") as tmp_in:
            tmp_in.write(source.encode("utf-8"))
            tmp_in.flush()
            tmp_out = tmp_in.name + ".out"

        process = subprocess.run(
            ["ptop", tmp_in.name, tmp_out],
            capture_output=True,
            check=False,
        )

        if process.returncode != 0:
            return None, f"Pascal formatter error: {process.stderr.decode('utf-8')}"

        with open(tmp_out, "r", encoding="utf-8") as f:
            formatted = f.read()

        return formatted, None
    except Exception as e:
        return None, f"Pascal formatter execution error: {e}"
    finally:
        try:
            os.remove(tmp_in.name)
            os.remove(tmp_out)
        except Exception:
            pass
