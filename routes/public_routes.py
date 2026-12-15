from flask import Blueprint, render_template, request
from services.saude_service import calcular, biometria

bp = Blueprint('public',__name__)


@bp.get('/')
def index():
    return render_template('index.html')


@bp.get('/sobre')
def sobre():
    return render_template('sobre.html')


@bp.post('/calcular')
def calculadora():
    try:
        resultado = calcular(request.form.get('peso'),biometria(request.form))
        return render_template('index.html',resultado=resultado)
    except ValueError as e:
        return render_template('index.html',erros=[str(e)]),400
