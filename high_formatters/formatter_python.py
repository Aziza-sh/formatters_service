import black
from black import FileMode
from typing import Tuple, Optional


def format_python_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        formatted = black.format_str(source, mode=FileMode())
        return formatted, None
    except black.InvalidInput as e:
        return None, f"Invalid Python input: {e}"
    except Exception as e:
        return None, f"Python formatter error: {e}"
