import inspect
import json
import logging

from fastapi import Request
from loguru import logger as _logger
from logging.handlers import SocketHandler

from .config import PROJECT_NAME, LOGSTASH_HOST, LOGSTASH_PORT


class CustomLogger:
    def __init__(self, service_name: str, logstash_host: str, logstash_port: int, level=logging.INFO):
        self.service_name = service_name
        self.level = level
        self.sock_handler = SocketHandler(logstash_host, logstash_port)

        self._logger = _logger
        self._logger.remove()
        self._base = self._logger.bind(service=self.service_name)

        # Добавляем кастомный sink
        self._base.add(self._logstash_sink, level=self.level)

    def _get_call_info(self):
        frame = inspect.currentframe().f_back.f_back
        return frame.f_code.co_filename.split("/")[-1], frame.f_lineno, frame.f_code.co_name

    def _logstash_sink(self, message):
        """
        message — это уже объект Loguru Message (record), у которого есть .record
        """
        record = message.record
        data = {
            "service": self.service_name,
            "level": record["level"].name,
            "message": record["message"],
            "location": record["extra"].get("location", ""),
            "payload": record["extra"].get("payload", {}),
            "payload_raw": json.dumps(record["extra"].get("payload", {}), ensure_ascii=False)
        }
        # Сериализуем в JSON и отправляем в SocketHandler
        try:
            self.sock_handler.send(
                (json.dumps(data, ensure_ascii=False) + "\n").encode()
            )
        except Exception as exc:
            self._logger.error(f"Logstash send error: {exc}")

    def info(self, msg: str, data: dict | None=None):
        data = data or {}
        file, line, func = self._get_call_info()
        self._base.bind(
            payload=data,
            location=f"{file}:{line} {func}",
        ).info(msg)

    def error(self, err: str, data: dict | str =None):
        data = data or {}
        file, line, func = self._get_call_info()
        self._base.bind(
            payload=data,
            location=f"{file}:{line} {func}"
        ).error(err)

    def exception(self, err: Exception, data: dict | str =None):
        data = data or {}
        file, line, func = self._get_call_info()
        # Если передан Exception, можно включить type + str
        message = f"{type(err).__name__}: {err}"
        self._base.bind(
            payload=data,
            location=f"{file}:{line} {func}"
        ).exception(message)

    @staticmethod
    def get_request_info(request: Request) -> dict:
        """
        Собирает полезную информацию о HTTP-запросе для логирования.

        Args:
            request (Request): объект FastAPI Request

        Returns:
            dict: словарь с информацией о запросе
        """
        return {
            "client_ip": request.client.host if request.client else None,
            "client_port": request.client.port if request.client else None,
            "method": request.method,
            "path": request.url.path,
            "full_url": str(request.url),
            "query_params": dict(request.query_params)
        }


logger = CustomLogger(
    PROJECT_NAME,
    LOGSTASH_HOST,
    LOGSTASH_PORT,
    logging.INFO
)
