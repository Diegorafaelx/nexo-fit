from flask import Blueprint, render_template, request, redirect, session, g
from services import banco, agora
from services import tracking_service as tracking
from services.auth_service import salvar, iniciar
from utils.decorators import login_required

bp = Blueprint('user',__name__)


@bp.get('/dashboard')
@login_required
def dashboard(erro=None):
    uid = session['user_id']
    itens = tracking.historico(uid)
    lista = g.usuario.get('treinos',[])
    resumo = dict(total=len(lista),minutos=sum(t['minutos'] for t in lista))
    return render_template('dashboard.html', resumo=resumo, stats=False, itens=itens, metas=tracking.metas(uid,itens),
                           periodos=tracking.PERIODOS, hoje=agora()[:10], erros=[erro] if erro else [])


@bp.post('/historico/novo')
@login_required
def novo():
    try:
        tracking.registrar(g.usuario,request.form,request.files.get('foto'))
        return redirect('/dashboard?ok=medida#evolucao')
    except ValueError as e:
        return dashboard(str(e)),400


@bp.post('/metas')
@login_required
def metas():
    try:
        tracking.definir_meta(session['user_id'],request.form)
        return redirect('/dashboard?ok=meta#metas')
    except ValueError as e:
        return dashboard(str(e)),400


@bp.post('/metas/<mid>/alternar')
@login_required
def alternar(mid):
    tracking.alternar(session['user_id'],mid)
    return redirect('/dashboard#metas')


@bp.route('/perfil',methods=['GET','POST'])
@login_required
def perfil():
    if request.method=='POST':
        uid = session['user_id']
        if request.form.get('acao')=='desativar':
            banco().save('usuarios',uid,{'ativo':False})
            session.clear()
            return redirect('/login?ok=inativa')
        try:
            salvar(request.form,g.usuario)
            g.novo_login = banco().get('usuarios',uid)
            iniciar(g.novo_login)
            return redirect('/perfil?ok=perfil')
        except ValueError as e:
            return render_template('profile.html',erros=[str(e)]),400
    return render_template('profile.html')

ATIVIDADES = ("Musculação", "Caminhada", "Corrida", "Ciclismo", "Mobilidade", "Outro")


@bp.route('/treinos',methods=['GET','POST'])
@login_required
def treinos():
    from uuid import uuid4
    erros = []
    lista = g.usuario.get('treinos',[])
    if request.method == 'POST':
        atividade = request.form.get('atividade','')
        minutos = request.form.get('minutos',type=int)
        if atividade not in ATIVIDADES or not minutos or not 1 <= minutos <= 600:
            erros.append('Selecione uma atividade e informe de 1 a 600 minutos.')
        else:
            registro = dict(id=uuid4().hex,atividade=atividade,minutos=minutos,criado_em=agora())
            banco().save('usuarios',session['user_id'],{'treinos':lista+[registro]})
            return redirect('/treinos')
    return render_template('treinos.html',treinos=lista[::-1],atividades=ATIVIDADES,erros=erros), (400 if erros else 200)


@bp.post('/treinos/<treino_id>/excluir')
@login_required
def excluir_treino(treino_id):
    from flask import abort
    lista = g.usuario.get('treinos',[])
    nova = [i for i in lista if i['id']!=treino_id]
    if len(lista)==len(nova):
        abort(404)
    banco().save('usuarios',session['user_id'],{'treinos':nova})
    return redirect('/treinos')

