import subprocess
import tempfile
import os
from typing import Tuple, Optional


def format_csharp_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile("w+", suffix=".cs", delete=False) as tmp_file:
            tmp_file.write(source)
            tmp_path = tmp_file.name

        result = subprocess.run(
            ["dotnet", "csharpier", tmp_path], capture_output=True, text=True
        )

        if result.returncode != 0:
            return None, result.stderr.strip() or "CSharpier (.NET) formatting failed"

        with open(tmp_path, "r", encoding="utf-8") as f:
            formatted = f.read()

        return formatted, None

    except FileNotFoundError:
        return None, "dotnet or csharpier not found in PATH"
    except Exception as e:
        return None, f"CSharpier execution error: {str(e)}"
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
