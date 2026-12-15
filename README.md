# Nexo Fit | Portal Saúde & Bem-Estar

[**Acessar o Nexo Fit**](https://nexo-fit-gcwy.onrender.com)

O Nexo Fit é um projeto acadêmico desenvolvido para a atividade AT09. O portal permite registrar treinos, acompanhar medidas corporais e comparar os resultados com metas pessoais.

## Funcionalidades

- Calculadora de IMC e percentual de gordura sem necessidade de cadastro.
- Cadastro, login e edição do perfil.
- Diário de treinos com registro de atividade e duração.
- Histórico de medidas com fotos, gráficos e metas de peso ou percentual de gordura.
- Painel administrativo para gerenciar usuários e permissões.

## Tecnologias

O projeto usa Python com Flask e Jinja2, HTML, CSS e JavaScript. Os gráficos são gerados com Chart.js. A versão publicada no Render usa o Firebase Firestore para armazenar usuários, medições e metas.

## Como executar localmente

Com o Python 3.12 instalado, abra o terminal na pasta do projeto e execute os comandos abaixo.

```bash
python -m pip install -r requirements.txt
python app.py
```

Abra [localhost:5000](http://localhost:5000) no navegador. Sem credenciais do Firebase, o portal usa um banco SQLite local para demonstração.
