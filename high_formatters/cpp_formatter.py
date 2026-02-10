import subprocess
import tempfile
from pathlib import Path
from typing import Tuple, Optional


def format_cpp_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir) / "code.cpp"
        tmp_path.write_text(source, encoding="utf-8")

        try:
            result = subprocess.run(
                ["clang-format", str(tmp_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=5,
            )
        except FileNotFoundError:
            return None, "clang-format не установлен"
        except subprocess.TimeoutExpired:
            return None, "clang-format timeout"

        if result.returncode != 0:
            return None, f"clang-format error:\n{result.stderr.strip()}"

        return result.stdout, None
