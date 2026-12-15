# Nexo Fit | Portal Saúde & Bem-Estar

Aplicação acadêmica Flask com Jinja2. A interface original está em `static/css/base.css`. Os estilos acrescentados ficam em `static/css/style.css`. O diário de treinos foi preservado. A calculadora pública funciona sem salvar os valores.

## Abrir no Windows

Na pasta descompactada, abra **Iniciar Nexo Fit.cmd**. O atalho tenta usar as dependências já preparadas neste computador. Em outro computador, instale Python 3.12 com o comando python disponível no PATH. O atalho cria .venv na primeira execução se necessário, baixa as dependências e abre o navegador em uma porta livre. Mantenha o terminal aberto. Encerre com Ctrl+C.

Para instalar e executar manualmente no PowerShell, use a pasta que contém app.py.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abra http://127.0.0.1:5000. Se a porta estiver ocupada, rode iniciar.py no lugar de app.py.

## Executar no Codespaces

Use uma pasta ou branch separada para preservar o trabalho anterior. O ZIP contém os arquivos na raiz. Extraia em uma pasta vazia. Não misture os templates ou o banco da versão antiga.

```bash
python -m pip install -r requirements.txt
python app.py
```

Em **Ports**, mantenha a porta 5000 privada e abra o endereço HTTPS. Se precisar de outra porta, use `PORT=5001 python app.py`.

## Configuração e contas

Sem credenciais, o rodapé indica demonstração SQLite. Os documentos ficam em instance/demo.db. A chave local é criada automaticamente. A instalação nova começa vazia. Os dados antigos do Codespace não foram importados. O cadastro exige idade, sexo e altura, ausentes na versão anterior.

Crie uma conta. Para liberar a administração, no terminal do servidor e com o mesmo ambiente do app, execute `python -m flask --app app promover seu-email@example.com` com o e-mail cadastrado. No Windows, use o executável Python do mesmo ambiente. Também é possível alterar manualmente o campo role do seu próprio documento para admin no console do Firestore. Atualize o painel. O primeiro cadastro público recebe o papel user como os demais.

Na página Sobre, a equipe aparece como “Equipe Nexo Fit”. Defina EQUIPE no .env ou na hospedagem com os nomes reais dos integrantes.

## Conectar o Firebase

1. Acesse o [Firebase Console](https://console.firebase.google.com/), crie ou escolha um projeto, abra Firestore Database e crie um banco padrão em modo de produção. Não libere acesso público às coleções.
2. Configure as [credenciais do Firebase Admin](https://firebase.google.com/docs/admin/setup?hl=pt-br) no ambiente do servidor. Para teste local, copie .env.example para .env e use GOOGLE_APPLICATION_CREDENTIALS com o caminho absoluto de um JSON de conta de serviço guardado fora do projeto. No Codespaces, prefira um segredo FIREBASE_CREDENTIALS_JSON com o conteúdo JSON completo. Não envie a chave por chat nem ao repositório.
3. Gere SECRET_KEY com `python -c "import secrets; print(secrets.token_hex(32))"` e guarde o resultado no ambiente. Reinicie o servidor. Não configure FIRESTORE_EMULATOR_HOST ao usar a nuvem.
4. Cadastre uma conta, faça uma medição com imagem fictícia e adicione uma meta. Confira no console as coleções raiz usuarios, historico_medidas e metas ligadas por user_id. O banco de demonstração fica separado. O [SDK do servidor](https://firebase.google.com/docs/firestore/security/rules-structure) usa IAM. A aplicação verifica o proprietário antes de fornecer dados ou fotos.

## O que apresentar

- Mostre a calculadora sem login. Teste peso 80 kg, altura 2 m, idade 30, sexo feminino. O IMC calculado é 20 e a estimativa de gordura é 25,5%. Nenhum registro é criado.
- Cadastre duas contas fictícias. Mostre o botão de senha, o aviso de Caps Lock e a preservação de e-mail após erro.
- Entre na primeira conta. Registre um treino, duas medições com fotos e uma meta. Altere o filtro do gráfico e a ordem da galeria. Conclua e reabra a meta. As linhas tracejadas representam metas abertas. O campo adicional metrica identifica o eixo. O progresso usa a distância até o alvo a partir do valor inicial.
- Mostre que a segunda conta não acessa a foto da primeira e recebe 403 em /admin/dashboard. Desative a segunda pelo perfil. A primeira, promovida pelo responsável, pode reativá-la pelo menu Usuários.
- Use fotos fictícias. Cada registro exige um JPG, JPEG, PNG ou WebP de até 8 MiB e 20 megapixels. O arquivo é regravado sem os metadados originais em static/uploads/evolucao/<user_id>/<historico_id>.<ext>. Nunca exponha esse diretório via servidor de arquivos que contorne o Flask.
- Evite apagar instance/ e uploads ao reiniciar. O diário de treinos fica no documento de usuário para manter as três coleções do enunciado. Esse modelo se destina a um histórico pequeno.

## Organização e critérios adotados

- app.py cria a aplicação, registra os Blueprints e aplica a proteção das rotas estáticas. A sessão assinada contém user_id, nome, email e role. A proteção CSRF e a verificação após troca de senha usam cookies separados. GET /logout exibe confirmação e POST encerra a sessão.
- config/ lê parâmetros e conecta o Firebase. services/ reúne autenticação, cálculos, histórico, metas e o adaptador local. routes/ trata os formulários. utils/decorators.py verifica acesso. Os templates usam base.html e header.html. Chart.js 4.4.9 está em static/js junto da licença.
- A calculadora foi limitada a adultos. Aplica a [equação de Deurenberg](https://pubmed.ncbi.nlm.nih.gov/2043597/) do enunciado, usando IMC sem arredondamento intermediário. O exemplo de documento do PDF não coincide com a fórmula. A aplicação prioriza a fórmula. O IMC usa os [limites 18,5, 25 e 30](https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html). Como o professor não fixou o cálculo de peso ideal, o campo peso_ideal usa IMC 22 como referência ilustrativa. Os cortes didáticos para gordura são 2/6/14/18/25 e 10/14/21/25/32 para os códigos 1 e 0. São estimativas educacionais, sem valor diagnóstico.

## Testes

```bash
python -m unittest discover -s tests -v
```

A suíte usa banco e imagens temporários. Para repetir com o emulador oficial do Firestore, inicie uma instância local em 127.0.0.1:8787 com o projeto demo-portal-saude. Execute `FIRESTORE_EMULATOR_HOST=127.0.0.1:8787 python -m unittest discover -s tests -v` no Bash. O emulador recebe documentos de teste. Não use credenciais de produção.

## Publicar no Render

1. Envie somente os arquivos desta versão para um repositório ou branch privada. Confira o .gitignore e deixe fora chaves, banco, .env e fotos.
2. Crie um Web Service no Render conectado à branch. Se app.py estiver dentro de uma subpasta, configure essa pasta como Root Directory. Escolha Python, build `pip install -r requirements.txt` e início `gunicorn app:app`. O Procfile está incluído.
3. Defina SECRET_KEY, FIREBASE_CREDENTIALS_JSON e EQUIPE no painel. Faça o deploy, abra a URL HTTPS e repita a apresentação com dados de teste. O servidor recusa a inicialização no Render e na Vercel sem as credenciais requeridas.
4. Entregue a URL pública com o Firestore funcionando. A URL do Codespace privado não substitui essa etapa.

O [disco gratuito do Render](https://render.com/docs/free) é efêmero. Os documentos ficam no Firestore, mas as fotos podem sumir após reinício. A galeria mostra um avatar quando o arquivo falta. A alternativa vercel.json grava fotos temporariamente em /tmp por restrições do ambiente. Para esta atividade, prefira o Render. Uma implantação com dados reais exigiria armazenamento privado persistente, política de retenção e revisão de segurança.

