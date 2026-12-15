from bisect import bisect_right
from math import isfinite


def numero(valor, nome, minimo, maximo):
    try:
        n = float(str(valor).replace(',', '.'))
        if isfinite(n) and minimo <= n <= maximo:
            return n
    except ValueError:
        pass
    raise ValueError(f'{nome} deve estar entre {minimo} e {maximo}.')


def biometria(form):
    idade = numero(form.get('idade'), 'Idade', 18, 120)
    if not idade.is_integer() or form.get('sexo') not in ('0','1'):
        raise ValueError('Informe a idade em anos completos e selecione o sexo.')
    return dict(idade=int(idade), sexo=int(form['sexo']),
                altura=numero(form.get('altura'), 'Altura em metros', 1, 2.5))


def calcular(peso, pessoa):
    peso = numero(peso,'Peso em kg', 20, 500)
    altura, sexo = pessoa['altura'], pessoa['sexo']
    imc = peso / altura**2
    gordura = 1.2*imc + 0.23*pessoa['idade'] - 10.8*sexo - 5.4
    classes = ['Magreza','Normal','Sobrepeso','Obesidade']
    faixas = ['Essencial','Atlético','Fitness','Aceitável','Obesidade']
    limites = [6,14,18,25] if sexo else [14,21,25,32]
    classe = faixas[bisect_right(limites,gordura)] if (2 if sexo else 10) <= gordura <= 100 else 'Fora da faixa estimada'
    return dict(peso=peso, altura=altura, imc=round(imc,2),
                classificacao_imc=classes[bisect_right([18.5,25,30],imc)],
                percentual_gordura=round(gordura,2), classificacao_gordura=classe,
                peso_ideal=round(22*altura**2,1))


def progresso(meta, medidas):
    if not medidas:
        return 0
    campo = meta['metrica']
    inicio = meta.get('inicio', medidas[0][campo])
    distancia = abs(meta['valor_alvo'] - inicio)
    falta = abs(meta['valor_alvo'] - medidas[-1][campo])
    return max(0, round(100*(1-falta/distancia))) if distancia else int(falta==0)*100
