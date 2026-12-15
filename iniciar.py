"""Atalho opcional para uma demonstração no próprio computador."""
import webbrowser
from threading import Timer
from werkzeug.serving import make_server
from app import app

if __name__ == '__main__':
    # A porta zero deixa o Windows selecionar uma porta disponível.
    servidor = make_server('127.0.0.1', 0, app, threaded=True)
    endereco = f'http://127.0.0.1:{servidor.server_port}/'
    print('Nexo Fit', endereco, '— pressione Ctrl+C para encerrar.', flush=True)
    Timer(0.5, webbrowser.open, args=[endereco]).start()
    servidor.serve_forever()
