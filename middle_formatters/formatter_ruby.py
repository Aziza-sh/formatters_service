import tempfile
import os
from typing import Tuple, Optional
import subprocess


def format_ruby_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    tmp_file_path = None
    try:
        with tempfile.NamedTemporaryFile("w+", delete=False, suffix=".rb") as tmp_file:
            tmp_file.write(source)
            tmp_file_path = tmp_file.name

        result = subprocess.run(
            ["rubocop", "-A", "--format", "files", tmp_file_path],
            capture_output=True,
            text=True,
        )

        with open(tmp_file_path, "r", encoding="utf-8") as f:
            formatted_code = f.read()

        return formatted_code, None

    except FileNotFoundError:
        return None, "rubocop tool not found"
    except subprocess.CalledProcessError as e:
        return None, f"Ruby formatting error: {e.stderr or e.stdout}"
    finally:
        if tmp_file_path and os.path.exists(tmp_file_path):
            os.remove(tmp_file_path)
