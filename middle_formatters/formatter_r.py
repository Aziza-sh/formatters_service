import subprocess
from typing import Tuple, Optional


def format_r_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        process = subprocess.run(
            [
                "Rscript",
                "-e",
                (
                    "con <- file('stdin'); "
                    "code <- readLines(con); close(con); "
                    "cat(styler::style_text(code), sep='\\n')"
                ),
            ],
            input=source.encode("utf-8"),
            capture_output=True,
            text=True,
        )

        if process.returncode != 0:
            return None, f"R formatting error: {process.stderr}"

        return process.stdout, None

    except FileNotFoundError:
        return None, "Rscript not found (is R installed?)"
    except Exception as e:
        return None, f"R formatting execution error: {e}"
