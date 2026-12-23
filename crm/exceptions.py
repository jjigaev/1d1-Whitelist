from django.db import OperationalError
from rest_framework.views import exception_handler

from .services import DatabaseBusy, is_sqlite_lock_error


def handle_api_exception(exc, context):
    if isinstance(exc, OperationalError) and is_sqlite_lock_error(exc):
        exc = DatabaseBusy()
    return exception_handler(exc, context)
