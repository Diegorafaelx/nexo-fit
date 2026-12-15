from datetime import date
from uuid import uuid4
from pathlib import Path
from flask import current_app, abort
from PIL import Image, ImageOps
from services import banco, agora
from services.saude_service import calcular, numero, progresso

PERIODOS = {'diario':'Diário','semanal':'Semanal','quinzenal':'Quinzenal','mensal':'Mensal'}


def historico(uid):
    return sorted(banco().find('historico_medidas',user_id=uid),key=lambda r:r['data_registro'])


def registrar(user, form, foto):
    periodo = form.get('periodicidade')
    nota = form.get('observacoes','').strip()
    if periodo not in PERIODOS or len(nota)>500:
        raise ValueError('Confira a periodicidade e limite as observações a 500 caracteres.')
    dados = calcular(form.get('peso'),user)
    ext = Path(foto.filename or '').suffix[1:].lower() if foto else ''
    formato = current_app.config['EXTENSIONS'].get(ext)
    if not formato:
        raise ValueError('Envie uma foto JPG, JPEG, PNG ou WebP.')
    if foto.stream.seek(0,2) > 8*1024*1024:
        raise ValueError("Use uma foto de até 8 MB.")
    foto.stream.seek(0)
    try:
        with Image.open(foto.stream) as img:
            if img.format != formato or img.width*img.height > 20000000:
                raise ValueError('Formato incompatível ou imagem acima de 20 megapixels.')
            # Regrava os pixels sem localização e demais metadados da câmera.
            imagem = ImageOps.exif_transpose(img).convert('RGB')
            imagem.thumbnail((1800,1800))
            imagem.info.clear()
    except (OSError,Image.DecompressionBombError,SyntaxError):
        raise ValueError('Não foi possível abrir a foto.') from None
    uid = user['user_id']
    hid = 'hist_' + uuid4().hex
    pasta = Path(current_app.config['UPLOAD_BASE_DIR']) / uid
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / f'{hid}.{ext}'
    dados.update(historico_id=hid,user_id=uid,periodicidade=periodo,observacoes=nota,
                 data_registro=agora(),url_foto=f'uploads/evolucao/{uid}/{arquivo.name}')
    try:
        imagem.save(arquivo,formato,quality=89)
        banco().save('historico_medidas',hid,dados)
    except Exception:
        arquivo.unlink(missing_ok=True)
        raise


def metas(uid, registros):
    lista = banco().find('metas',user_id=uid)
    for item in lista:
        item.setdefault('metrica','peso')
        item['progresso'] = progresso(item, registros)
    return sorted(lista,key=lambda m:(m['concluida'],m['prazo']))


def definir_meta(uid,form):
    titulo = form.get('titulo','').strip()
    campo = form.get('metrica')
    if not 1 <= len(titulo)<=80 or campo not in ('peso','percentual_gordura'):
        raise ValueError('Indique o título e o tipo de meta.')
    try:
        prazo = date.fromisoformat(form.get('prazo',''))
        if prazo.isoformat() < agora()[:10]:
            raise ValueError
    except ValueError:
        raise ValueError('Escolha hoje ou uma data futura.') from None
    valor = numero(form.get('valor_alvo'),'Alvo',*( (20,500) if campo=='peso' else (1,100) ))
    mid = 'meta_'+uuid4().hex
    dados = dict(meta_id=mid,user_id=uid,titulo=titulo,metrica=campo,valor_alvo=valor,
                 prazo=prazo.isoformat(),concluida=False,data_criacao=agora())
    registros = historico(uid)
    if registros:
        dados['inicio'] = registros[-1][campo]
    banco().save('metas',mid,dados)


def alternar(uid,mid):
    meta = banco().get('metas',mid)
    if not meta or meta['user_id']!=uid:
        abort(404)
    banco().save('metas',mid,{'concluida':not meta['concluida']})

