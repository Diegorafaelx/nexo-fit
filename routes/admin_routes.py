from flask import Blueprint, render_template, request, redirect
from services import banco
from services.auth_service import publico, alterar, salvar
from utils.decorators import admin_required

bp = Blueprint('admin',__name__,url_prefix='/admin')


@bp.get('/dashboard')
@admin_required
def dashboard():
    todos = [publico(u) for u in banco().find('usuarios')]
    q = request.args.get('q','').strip().casefold()
    users = [u for u in todos if q in (u['nome']+' '+u['email']).casefold()]
    return render_template('admin_dashboard.html', users=users, total=len(todos),
                           admins=sum(u['role']=='admin' for u in todos),
                           registros=len(banco().find('historico_medidas')))


@bp.route('/usuario/novo',methods=['GET','POST'])
@admin_required
def novo():
    if request.method=='POST':
        try:
            salvar(request.form)
            return redirect('/admin/dashboard')
        except ValueError as e:
            return render_template('register.html',admin=True,erros=[str(e)]),400
    return render_template('register.html',admin=True)


@bp.post('/usuario/<uid>/<campo>')
@admin_required
def mudar(uid,campo):
    alterar(uid,campo)
    return redirect('/admin/dashboard')


@bp.route('/usuario/<uid>/editar',methods=['GET','POST'])
@admin_required
def editar(uid):
    from flask import abort, session
    if uid == session['user_id']:
        return redirect('/perfil')
    user = banco().get('usuarios',uid)
    if not user:
        abort(404)
    alvo = publico(user)
    if request.method=='POST':
        try:
            salvar(request.form,alvo)
            return redirect('/admin/dashboard')
        except ValueError as e:
            return render_template('profile.html',alvo=alvo,erros=[str(e)]),400
    return render_template('profile.html',alvo=alvo)
