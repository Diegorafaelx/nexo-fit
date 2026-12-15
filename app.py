"""Portal Saúde & Bem-Estar — aplicação Flask com Blueprints."""
import hmac
import os
import secrets
from pathlib import Path
import click
from flask import Flask, abort, g, request, session, render_template, send_from_directory
from config.settings import settings
from config.firebase_config import Firestore
from services import banco
from services.auth_service import publico
from services.demo import Demo
from routes import public_routes, auth_routes, user_routes, admin_routes


def create_app(test_config=None):
    app = Flask(__name__, static_folder=None)
    app.config.update(settings(bool(test_config)))
    app.config.update(test_config or {})
    app.extensions['banco'] = Demo(app.config['DATABASE']) if app.config['DEMO'] else Firestore()
    for module in (public_routes, auth_routes, user_routes, admin_routes):
        app.register_blueprint(module.bp)

    # Apenas diretórios públicos podem ser entregues sem verificar a conta.
    @app.get('/static/<path:filename>')
    def static(filename):
        partes = filename.split('/')
        if len(partes)==2 and partes[0] in ('css','js','images'):
            return send_from_directory(Path(app.root_path)/'static'/partes[0],partes[1])
        if len(partes)==4 and partes[:2]==['uploads','evolucao']:
            if not g.usuario or partes[2]!=session['user_id']:
                abort(404)
            return send_from_directory(Path(app.config['UPLOAD_BASE_DIR'])/partes[2],partes[3])
        abort(404)

    def assinatura(usuario):
        payload = usuario['user_id'] + ':' + usuario['senha_hash']
        return hmac.digest(app.secret_key.encode(),payload.encode(),'sha256').hex()

    @app.before_request
    def verificar_sessao():
        g.usuario = None
        g.csrf = request.cookies.get('portal_csrf') or secrets.token_urlsafe(32)
        if request.endpoint=='static' and not request.view_args['filename'].startswith('uploads/'):
            return
        if 'user_id' in session:
            user = banco().get('usuarios',session['user_id'])
            if user and user['ativo'] and hmac.compare_digest(request.cookies.get('portal_auth','').encode(),assinatura(user).encode()):
                g.usuario = publico(user)
                session.update({k:user[k] for k in ('nome','email','role')})
            else:
                session.clear()
        if request.method=='POST' and not hmac.compare_digest(g.csrf.encode(),request.form.get('_csrf','').encode()):
            abort(400)

    @app.after_request
    def proteger(response):
        opts = dict(httponly=True,secure=app.config['SESSION_COOKIE_SECURE'],samesite='Lax')
        if hasattr(g,'novo_login'):
            response.set_cookie('portal_auth',assinatura(g.novo_login),**opts)
            g.csrf = secrets.token_urlsafe(32)
        elif not session.get('user_id') and request.cookies.get('portal_auth'):
            response.delete_cookie('portal_auth')
        if request.endpoint!='static' and hasattr(g,'csrf'):
            response.set_cookie('portal_csrf',g.csrf,**opts)
        response.headers['Cache-Control']='private, no-store'
        response.headers['X-Content-Type-Options']='nosniff'
        response.headers['Referrer-Policy']='same-origin'
        response.headers['Content-Security-Policy']="default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
        return response

    @app.template_filter('br')
    def br(data):
        return '/'.join(data[:10].split('-')[::-1])

    @app.template_filter('num')
    def num(n):
        return str(n).replace('.',',')

    @app.errorhandler(400)
    @app.errorhandler(401)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(405)
    @app.errorhandler(413)
    def erro(e):
        return render_template('erro.html',codigo=e.code),e.code

    @app.cli.command('promover')
    @click.argument('email')
    def promover(email):
        """Promove uma conta já cadastrada, somente pelo terminal do servidor."""
        users = banco().find('usuarios',email=email.lower())
        if len(users)!=1:
            raise click.ClickException('Confira o e-mail cadastrado.')
        banco().save('usuarios',users[0]['user_id'],{'role':'admin'})
        click.echo('Perfil de administrador ativado.')

    return app


app = create_app()
if __name__ == '__main__':
    app.run(host='0.0.0.0' if os.getenv('CODESPACES') else '127.0.0.1',
            port=int(os.getenv('PORT','5000')),debug=False)
