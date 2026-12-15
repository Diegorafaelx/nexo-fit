from flask import Blueprint, render_template, request, redirect, session, g
from services.auth_service import salvar, autenticar, iniciar

bp = Blueprint('auth',__name__)


@bp.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        try:
            g.novo_login = autenticar(request.form)
            iniciar(g.novo_login)
            return redirect('/dashboard')
        except ValueError as e:
            return render_template('login.html',erros=[str(e)]),401
    return render_template('login.html')


@bp.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        try:
            salvar(request.form)
            return redirect('/login?ok=cadastro')
        except ValueError as e:
            return render_template('register.html',erros=[str(e)]),400
    return render_template('register.html')


@bp.route('/logout',methods=['GET','POST'])
def logout():
    if request.method=='GET':
        return render_template('logout.html')
    session.clear()
    return redirect('/')
