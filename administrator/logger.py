import sys
import logging
import inspect
import uuid

from traceback import TracebackException
from loguru import logger as _logger
from logging.handlers import SocketHandler


class InterceptHandler(logging.Handler):
    def __init__(self, outer):
        super().__init__()
        self.outer = outer
        self.logger = _logger.patch(self.add_default_extras)

    def add_default_extras(self, record) -> bool:
        extra = record["extra"]
        extra.setdefault("location", "")
        extra.setdefault("function", "")
        extra.setdefault("payload", {})
        extra.setdefault("service", self.outer.service_name)
        extra.setdefault("request_id", "")
        return True

    def emit(self, record):
        try:
            level = self.logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        self.logger.opt(
            depth=6,
            exception=record.exc_info
        ).log(level, record.getMessage())


class CustomLogger:
    def __init__(self, service_name: str = "unknown", level: int = logging.INFO):
        self.service_name = service_name
        self.level = level
        self._logger = _logger
        self.intercept_handler = InterceptHandler(self)
        self.sock_handler = SocketHandler("logstash", 5000)
        self._init_logger()

    def _patch_logging(self):
        logging.root.handlers = [self.intercept_handler, self.sock_handler]
        logging.root.setLevel(self.level)

        for name in list(logging.root.manager.loggerDict.keys()):
            log = logging.getLogger(name)
            log.handlers = [self.intercept_handler]
            log.propagate = False

        logging.lastResort = self.intercept_handler

    def _init_logger(self):
        self._logger.remove()

        self._base = self._logger.bind(service=self.service_name)

        self._base.add(
            sys.stderr,
            colorize=True,
            format=(
                "\n<green>{time:HH:mm:ss DD.MM.YYYY}</green> | "
                "<level>{level}</level> | "
                "<cyan>{extra[service]}</cyan> | "
                "<fg #ff8c00>{extra[location]}</> "
                "<magenta>{extra[function]}</>\n"
                "<level>{message}</level>\n"
                "<cyan>{extra[payload]}</>\n"
            ),
            level=self.level,
        )

        self._base.add(
            sys.stdout,
            serialize=True,
            level=self.level,
        )

        self._patch_logging()

    def bind_request(self, request_id: str | None = None):
        if not request_id:
            request_id = str(uuid.uuid4())
        return self._base.bind(request_id=request_id)

    def _get_call_info(self):
        frame = inspect.currentframe().f_back.f_back
        return (
            frame.f_code.co_filename.split("/")[-1],
            frame.f_lineno,
            frame.f_code.co_name,
        )

    def info(self, msg: str = "", data: dict | None = None, request_id: str | None = None):
        data = data or {}
        file, line, func = self._get_call_info()

        logger_instance = self._base
        if request_id:
            logger_instance = logger_instance.bind(request_id=request_id)

        logger_instance.bind(
            location=f"{file}:{line}",
            function=func,
            payload=data,
        ).info(msg)

    def error(self, error: Exception | str, data: dict | None = None, request_id: str | None = None):
        data = data or {}

        if isinstance(error, Exception):
            tb = TracebackException.from_exception(error)

            if tb.stack:
                origin = tb.stack[-1]
                file = origin.filename.split("/")[-1]
                line = origin.lineno
                func = origin.name
            else:
                file, line, func = "unknown", 0, "unknown"

            message = str(error)
        else:
            file, line, func = self._get_call_info()
            message = error

        logger_instance = self._base
        if request_id:
            logger_instance = logger_instance.bind(request_id=request_id)

        logger_instance.bind(
            location=f"{file}:{line}",
            function=func,
            payload=data,
        ).error(message)


logger = CustomLogger("administrator", logging.INFO)

