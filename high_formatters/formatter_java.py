import subprocess, tempfile, os
from typing import Tuple, Optional


def format_java_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile("w+", suffix=".java", delete=False) as tmp:
            tmp.write(source)
            tmp_path = tmp.name

        result = subprocess.run(
            ["java-format", tmp_path], capture_output=True, text=True
        )

        if result.returncode != 0:
            return None, result.stderr.strip()

        return result.stdout, None

    except FileNotFoundError:
        return None, "java-format tool not found"
    except Exception as e:
        return None, f"Java formatter execution error: {str(e)}"
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
