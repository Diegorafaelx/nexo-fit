from datetime import datetime
from zoneinfo import ZoneInfo
from flask import current_app


def banco():
    return current_app.extensions['banco']


def agora():
    return datetime.now(ZoneInfo('America/Sao_Paulo')).strftime('%Y-%m-%d %H:%M:%S')
