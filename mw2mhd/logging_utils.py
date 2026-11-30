import copy
import logging
import os
import sys
from pathlib import Path
from typing import TextIO

LOG_FORMAT = (
    "[%(asctime)s] %(levelname)s [%(name)s.%(funcName)s:%(lineno)d] %(message)s"
)
LOG_DATE_FORMAT = "%d/%b/%Y %H:%M:%S"

RESET = "\x1b[0m"
LEVEL_COLORS = {
    logging.DEBUG: "\x1b[36m",  # cyan
    logging.INFO: "\x1b[32m",  # green
    logging.WARNING: "\x1b[33m",  # yellow
    logging.ERROR: "\x1b[31m",  # red
    logging.CRITICAL: "\x1b[1;31m",  # bold red
}


class ColorFormatter(logging.Formatter):
    def __init__(self, fmt: str, *, datefmt: str, stream: TextIO) -> None:
        super().__init__(fmt, datefmt)
        self.stream = stream

    def format(self, record: logging.LogRecord) -> str:
        if "NO_COLOR" in os.environ or not self.stream.isatty():
            return super().format(record)

        color = LEVEL_COLORS.get(record.levelno)
        if color is None:
            return super().format(record)

        colored_record = copy.copy(record)
        colored_record.levelname = f"{color}{record.levelname}{RESET}"
        return super().format(colored_record)


def configure_logging(
    *,
    log_file_path: str | Path | None = None,
    verbose: bool = False,
) -> None:
    level = logging.DEBUG if verbose else logging.INFO

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(
        ColorFormatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT, stream=sys.stdout)
    )
    handlers: list[logging.Handler] = [console_handler]
    if log_file_path is not None:
        log_path = Path(log_file_path)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(
            logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)
        )
        handlers.append(file_handler)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.setLevel(level)
    for handler in handlers:
        handler.setLevel(level)
        root_logger.addHandler(handler)

    logging.getLogger("fake_useragent").setLevel(logging.ERROR)
    logging.getLogger("httpx").setLevel(logging.ERROR)
    logging.getLogger("httpx2").setLevel(logging.ERROR)
