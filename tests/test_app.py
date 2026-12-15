"""Regressão do Nexo Fit e critérios do portal. Nunca aponta a suíte para a nuvem."""
import io
import os
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4
from PIL import Image
from app import create_app
from services.saude_service import calcular

EMULADOR = os.getenv('FIRESTORE_EMULATOR_HOST')=='127.0.0.1:8787'


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        path = Path(self.tmp.name)
        self.app = create_app(dict(TESTING=True, DATABASE=path/'teste.db', UPLOAD_BASE_DIR=path,
                                   DEMO=not EMULADOR, SECRET_KEY='somente-testes', SESSION_COOKIE_SECURE=False))
        self.db = self.app.extensions['banco']
        self.client = self.app.test_client()
        self.client.get('/')
        self.email = uuid4().hex+'@example.com'
        self.dados = dict(nome='Teste Nexo', email=self.email, idade='25', altura='1.75',
                          sexo='1', senha='Teste12345', confirmar_senha='Teste12345')

    def post(self, url, **data):
        data['_csrf'] = self.client.get_cookie('portal_csrf').value
        return self.client.post(url,data=data)

    def entrar(self):
        self.assertEqual(self.post('/register',role='admin',**self.dados).status_code,302)
        self.assertEqual(self.post('/login',**self.dados).status_code,302)
        return self.db.find('usuarios',email=self.email)[0]['user_id']

    def test_publico(self):
        for page in ['/','/sobre','/login','/register','/logout']:
            self.assertEqual(self.client.get(page).status_code,200)
        self.assertEqual(self.client.get('/math').status_code,404)
        self.assertEqual(self.client.get('/dashboard').status_code,401)
        self.assertEqual(self.client.get('/perfil',headers={'Accept':'text/html'}).status_code,302)
        antes = len(self.db.find('historico_medidas'))
        self.assertIn('23,02',self.post('/calcular',peso='70.5',**self.dados).text)
        self.assertEqual(len(self.db.find('historico_medidas')),antes)
        self.assertEqual(self.post('/calcular',peso='NaN',**self.dados).status_code,400)

    def test_calculos(self):
        r = calcular(80,dict(altura=2,sexo=0,idade=30))
        self.assertEqual((r['imc'],r['percentual_gordura'],r['peso_ideal']),(20,25.5,88))
        for n,c in [(18,'Magreza'),(18.5,'Normal'),(25,'Sobrepeso'),(30,'Obesidade')]:
            self.assertEqual(calcular(n*4,dict(altura=2,sexo=1,idade=30))['classificacao_imc'],c)

    def test_cadastro_sessao(self):
        uid = self.entrar()
        u = self.db.get('usuarios',uid)
        self.assertTrue(u['senha_hash'].startswith('pbkdf2:sha256'))
        self.assertEqual(u['role'],'user')
        with self.client.session_transaction() as s:
            self.assertEqual(set(s),{'user_id','nome','email','role'})
        self.assertNotIn(u['senha_hash'],self.client.get('/perfil').text)
        self.assertEqual(self.post('/register',**self.dados).status_code,400)
        self.assertEqual(self.post('/logout').status_code,302)
        self.assertEqual(self.client.get('/dashboard').status_code,401)
        self.assertIn(self.email,self.post('/login',email=self.email,senha='errada').text)

    def test_csrf(self):
        self.assertEqual(self.client.post('/register',data=self.dados).status_code,400)

    def test_administracao(self):
        uid = self.entrar()
        self.assertEqual(self.client.get('/admin/dashboard').status_code,403)
        self.db.save('usuarios',uid,{'role':'admin'})
        self.assertEqual(self.client.get('/admin/dashboard').status_code,200)
        outro = dict(self.dados,email='outro'+self.email)
        self.assertEqual(self.post('/admin/usuario/novo',**outro).status_code,302)
        alvo = self.db.find('usuarios',email=outro['email'])[0]['user_id']
        link = f'/admin/usuario/{alvo}/editar'
        self.assertIn(outro['email'],self.client.get(link).text)
        self.assertEqual(self.post(link,**dict(outro,nome='Editado')).status_code,302)
        self.assertEqual(self.db.get('usuarios',alvo)['nome'],'Editado')
        for campo in ['role','ativo']:
            self.assertEqual(self.post(f'/admin/usuario/{alvo}/{campo}').status_code,302)
        user = self.db.get('usuarios',alvo)
        self.assertEqual((user['role'],user['ativo']),('admin',False))
        self.assertEqual(self.post('/login',**outro).status_code,401)
        self.assertEqual(self.post(f'/admin/usuario/{uid}/ativo').status_code,403)

    def test_perfil_e_desativacao(self):
        uid = self.entrar()
        antigo = self.client.get_cookie('portal_auth').value
        dados = dict(self.dados,nome='Nova Conta',senha='OutraSenha1',confirmar_senha='OutraSenha1')
        self.assertEqual(self.post('/perfil',**dados).status_code,302)
        self.assertIn('Nova Conta',self.client.get('/perfil').text)
        self.client.set_cookie('portal_auth',antigo)
        self.assertEqual(self.client.get('/perfil').status_code,401)
        self.assertEqual(self.post('/login',**dados).status_code,302)
        self.assertEqual(self.post('/perfil',acao='desativar').status_code,302)
        self.assertFalse(self.db.get('usuarios',uid)['ativo'])
        self.assertEqual(self.client.get('/perfil').status_code,401)

    def test_fotos_e_metas(self):
        uid = self.entrar()
        for ext,fmt in [('png','PNG'),('jpg','JPEG'),('jpeg','JPEG'),('webp','WEBP')]:
            f = io.BytesIO()
            Image.new('RGB',(20,20),'green').save(f,fmt)
            f.seek(0)
            r = self.post('/historico/novo',peso='70.5',periodicidade='mensal',
                          foto=(f,'a.'+ext),observacoes='<b>teste</b>',user_id='outro')
            self.assertEqual(r.status_code,302)
        itens = self.db.find('historico_medidas',user_id=uid)
        self.assertEqual(len(itens),4)
        foto = itens[0]['url_foto']
        self.assertTrue(foto.startswith(f"uploads/evolucao/{uid}/{itens[0]['historico_id']}."))
        with self.client.get('/static/'+foto) as resp:
            self.assertEqual(resp.status_code,200)
        self.assertEqual(self.post('/metas',titulo='Meta',metrica='peso',valor_alvo='72',prazo='2099-01-01').status_code,302)
        meta = self.db.find('metas',user_id=uid)[0]
        link = '/metas/'+meta['meta_id']+'/alternar'
        self.assertEqual(self.post(link).status_code,302)
        self.assertTrue(self.db.get('metas',meta['meta_id'])['concluida'])
        self.assertIn('&lt;b&gt;teste',self.client.get('/dashboard').text)
        self.post('/logout')
        self.email = 'segundo'+self.email
        self.dados.update(email=self.email)
        self.entrar()
        self.assertEqual(self.client.get('/static/'+foto).status_code,404)
        self.assertEqual(self.post(link).status_code,404)
        self.assertNotIn(foto,self.client.get('/dashboard').text)

    def test_foto_invalida(self):
        uid = self.entrar()
        for foto in [None,(io.BytesIO(b'teste'),'x.jpg'),(io.BytesIO(b'teste'),'x.html')]:
            self.assertEqual(self.post('/historico/novo',foto=foto,peso='70',periodicidade='mensal').status_code,400)
        self.assertFalse(self.db.find('historico_medidas',user_id=uid))

    def test_treino(self):
        uid = self.entrar()
        self.assertEqual(self.post('/treinos',atividade='Corrida',minutos='30').status_code,302)
        self.assertIn('Corrida',self.client.get('/treinos').text)
        tid = self.db.get('usuarios',uid)['treinos'][0]['id']
        self.assertEqual(self.post('/treinos/'+tid+'/excluir').status_code,302)
        self.assertFalse(self.db.get('usuarios',uid)['treinos'])


