import sqlite3

from django.db import OperationalError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


class DatabaseBusy(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "The database is busy. Please retry shortly."


def handle_api_exception(exc, context):
    if isinstance(exc, OperationalError) and isinstance(exc.__cause__, sqlite3.OperationalError):
        # The low byte of an extended SQLite result code is the primary code.
        primary_code = getattr(exc.__cause__, "sqlite_errorcode", 0) & 0xFF
        if primary_code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            exc = DatabaseBusy()
    return exception_handler(exc, context)
