import cx_Oracle
from core.config import settings


def get_connection():
    connection = cx_Oracle.connect(
        settings.DB_USER,
        settings.DB_PASSWORD,
        settings.DB_DSN
    )
    return connection
