import subprocess
from typing import Tuple, Optional


def format_1c_code(source: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Форматируем 1С код через официальный docker-1c-server.
    Требуется установленный docker и скачанный образ docker-1c-server.
    """
    try:
        # Запускаем контейнер docker-1c-server и передаем код через stdin
        cmd = [
            "docker",
            "run",
            "--rm",
            "-i",
            "alexanderfefelov/1c-server:latest",
            "1c-format",
        ]
        process = subprocess.run(
            cmd, input=source.encode("utf-8"), capture_output=True, check=False
        )
        if process.returncode != 0:
            return None, process.stderr.decode("utf-8")
        return process.stdout.decode("utf-8"), None
    except FileNotFoundError:
        return None, "docker not found"
    except Exception as e:
        return None, str(e)
