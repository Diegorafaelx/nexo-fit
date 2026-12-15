import re
from uuid import uuid4
from flask import session, abort
from werkzeug.security import generate_password_hash, check_password_hash
from services import banco, agora
from services.saude_service import biometria

EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


def publico(user):
    return {k:v for k,v in user.items() if k != 'senha_hash'}


def salvar(form, atual=None):
    nome = form.get('nome','').strip()
    email = form.get('email','').strip().lower()
    senha = form.get('senha','')
    if not 2 <= len(nome) <= 100:
        raise ValueError('O nome deve ter de 2 a 100 caracteres.')
    if len(email)>254 or not EMAIL.fullmatch(email):
        raise ValueError('Informe um e-mail válido.')
    dados = dict(nome=nome, email=email, **biometria(form))
    if not atual or senha or form.get('confirmar_senha'):
        if not (8 <= len(senha) <= 128 and re.search('[A-Za-z]',senha) and re.search('[0-9]',senha)):
            raise ValueError('Use de 8 a 128 caracteres, com letras e números.')
        if senha != form.get('confirmar_senha'):
            raise ValueError('As senhas precisam ser iguais.')
        dados['senha_hash'] = generate_password_hash(senha, method='pbkdf2:sha256')
    if atual:
        uid = atual['user_id']
    else:
        uid = 'usr-' + uuid4().hex
        dados.update(user_id=uid, role='user', ativo=True, data_cadastro=agora())
    banco().save('usuarios',uid,dados)
    return uid


def autenticar(form):
    email = form.get('email','').lower().strip()
    senha = form.get('senha','')
    for user in banco().find('usuarios',email=email):
        if user['ativo'] and len(senha)<=128 and check_password_hash(user['senha_hash'],senha):
            return user
    raise ValueError('E-mail ou senha incorretos, ou conta desativada.')


def iniciar(user):
    session.clear()
    session.update({k:user[k] for k in ('user_id','nome','email','role')})


def alterar(uid, campo):
    user = banco().get('usuarios',uid)
    if not user:
        abort(404)
    if uid == session['user_id'] or campo not in ('ativo','role'):
        abort(403)
    valor = not user['ativo'] if campo=='ativo' else ('user' if user['role']=='admin' else 'admin')
    banco().save('usuarios',uid,{campo:valor})
