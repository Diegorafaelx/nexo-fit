import os
import secrets
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')


def settings(test=False):
    cloud = bool(os.getenv('RENDER') or os.getenv('VERCEL'))
    local = Path('/tmp/portal') if os.getenv('VERCEL') else ROOT / 'instance'
    key = os.getenv('SECRET_KEY')
    credentials = os.getenv('FIREBASE_CREDENTIALS_JSON') or os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    if cloud and not test and (not credentials or not key):
        raise RuntimeError('Configure SECRET_KEY e FIREBASE_CREDENTIALS_JSON na hospedagem.')
    if not test and not credentials:
        local.mkdir(parents=True, exist_ok=True)
    if not key and not test:
        local.mkdir(parents=True, exist_ok=True)
        path = local / 'secret.key'
        try:
            with path.open('x') as f:
                f.write(secrets.token_hex(32))
        except FileExistsError:
            pass
        key = path.read_text().strip()
    return dict(SECRET_KEY=key, DEMO=not (credentials or os.getenv("FIRESTORE_EMULATOR_HOST")), DATABASE=local / 'demo.db',
                UPLOAD_BASE_DIR=local / 'evolucao' if os.getenv('VERCEL') else ROOT / 'static/uploads/evolucao',
                EXTENSIONS={'jpg':'JPEG','jpeg':'JPEG','webp':'WEBP','png':'PNG'},
                MAX_CONTENT_LENGTH=9*1024*1024, SESSION_COOKIE_HTTPONLY=True,
                SESSION_COOKIE_SAMESITE='Lax', PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
                SESSION_COOKIE_SECURE=cloud or os.getenv('CODESPACES') == 'true' or os.getenv('COOKIE_SECURE') == '1',
                EQUIPE=os.getenv('EQUIPE','Equipe Nexo Fit'))



