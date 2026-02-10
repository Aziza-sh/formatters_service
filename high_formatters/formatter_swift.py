import tempfile
import subprocess
import os
from typing import Tuple, Optional


def format_swift_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    tmp_file_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w+", delete=False, suffix=".swift"
        ) as tmp_file:
            tmp_file.write(source)
            tmp_file_path = tmp_file.name

        result = subprocess.run(
            ["swiftformat", tmp_file_path], capture_output=True, text=True
        )

        with open(tmp_file_path, "r", encoding="utf-8") as f:
            formatted_code = f.read()

        if result.returncode != 0:
            return None, result.stderr.strip() or "Unknown Swift formatting error"

        return formatted_code, None

    except FileNotFoundError:
        return None, "swiftformat tool not found"
    except Exception as e:
        return None, f"Swift formatter execution error: {str(e)}"
    finally:
        if tmp_file_path and os.path.exists(tmp_file_path):
            os.remove(tmp_file_path)
