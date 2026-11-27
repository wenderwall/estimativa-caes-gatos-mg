"""Classifica as divergências entre as fontes federal e estadual de cães vacinados nos anos de referência.

Em cada ano, os municípios são ordenados de duas formas: pelo código do IBGE, que é a ordem do anexo federal, e pela
ordem alfabética dos nomes da fonte federal, sem acentos, em minúsculas e sem hífens, com os espaços preservados
(comparação byte a byte, em ASCII). Cada valor federal divergente do estadual recebe uma das classes:
  - deslocamento: igual ao valor estadual do município seguinte em alguma das duas ordens;
  - município próximo: igual ao valor estadual de município a até três posições, em alguma das ordens;
  - diferença inferior a 10%: compatível com revisão do registro;
  - sem mecanismo identificado: as demais. A regra de correção adota o valor estadual também nestes casos, que
    alimentam os alertas de registro da interface, com o efeito da substituição pelo valor federal sobre a média
    canina dos anos de referência.
Os registros anulados por correção pontual (parametros.json) são listados à parte.

Entradas: base_mestre_corrigida.csv e a base de consulta (códigos de sete dígitos). Saída: divergencias.csv.
Uso: python classifica_divergencias.py"""
import unicodedata
import numpy as np, pandas as pd
from parametros import P

REF = P['anos']['referencia']
b = pd.read_csv('base_mestre_corrigida.csv', dtype={'cod6': str})
COD7 = pd.read_csv(P['base']['arquivo'], dtype={'cod6': str, 'cod7': str}).set_index('cod6').cod7
chave = lambda s: unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower().replace('-', '')

# média canina dos anos de referência (valores adotados, positivos), base do efeito da substituição
ref = b[b.ano.isin(REF)]
pos = lambda s: s[(s > 0) & s.notna()]


def media(cod6, ano=None, valor=None):
    s = ref[ref.cod6 == cod6].set_index('ano').caes_vac.copy()
    if ano is not None:
        s.loc[ano] = valor
    s = pos(s)
    return float(s.mean()) if len(s) else np.nan


linhas = []
for ano in REF:
    a = b[b.ano == ano].copy()
    if a.empty:
        continue
    a['ordem_cod'] = a.cod6.astype(int).rank(method='first').astype(int)
    a['chave'] = a.municipio.map(chave)
    assert a.chave.is_unique, f'nomes repetidos na chave alfabética em {ano}'
    a['ordem_alfa'] = a.chave.rank(method='first').astype(int)
    est_cod = a.sort_values('ordem_cod').set_index('ordem_cod').caes_vac_est
    est_alfa = a.sort_values('ordem_alfa').set_index('ordem_alfa').caes_vac_est
    div = a.caes_vac_est.notna() & (a.caes_vac_fed != a.caes_vac_est)
    for _, r in a[div | a.caes_fonte.str.startswith('ausente')].iterrows():
        fed, est = r.caes_vac_fed, r.caes_vac_est
        seg_c = est_cod.get(r.ordem_cod + 1, np.nan)
        seg_a = est_alfa.get(r.ordem_alfa + 1, np.nan)
        viz = [est_cod.get(r.ordem_cod + k, np.nan) for k in (-3, -2, -1, 2, 3)] + \
              [est_alfa.get(r.ordem_alfa + k, np.nan) for k in (-3, -2, -1, 2, 3)]
        if r.caes_fonte.startswith('ausente'):
            classe = 'anulado por correção pontual'
        elif fed == seg_c or fed == seg_a:
            classe = 'deslocamento'
        elif any(fed == v for v in viz):
            classe = 'município próximo'
        elif est > 0 and abs(fed / est - 1) < 0.10:
            classe = 'diferença inferior a 10%'
        else:
            classe = 'sem mecanismo identificado'
        ordem = ('código e alfabética' if fed == seg_c and fed == seg_a else 'código' if fed == seg_c
                 else 'alfabética' if fed == seg_a else '')
        m0 = media(r.cod6)
        mf = media(r.cod6, ano, fed) if classe == 'sem mecanismo identificado' else np.nan
        linhas.append(dict(ano=ano, cod6=r.cod6, cod7=COD7[r.cod6], municipio=r.municipio,
                           caes_vac_fed=fed, caes_vac_est=est, seguinte_codigo=seg_c, seguinte_alfabetica=seg_a,
                           classe=classe, ordem_deslocamento=ordem, media_adotada=round(m0, 1),
                           media_com_federal=round(mf, 1) if pd.notna(mf) else np.nan,
                           variacao_pct=round(100 * (mf / m0 - 1), 1) if pd.notna(mf) else np.nan))
d = pd.DataFrame(linhas)
d.to_csv('divergencias.csv', index=False)
res = d.groupby(['ano', 'classe']).size().to_dict()
alfa = d[(d.classe == 'deslocamento')].groupby(['ano', 'ordem_deslocamento']).size().to_dict()
print('classes por ano:', {f'{a}: {c}': int(n) for (a, c), n in res.items()},
      '| deslocamentos por ordem:', {f'{a}: {o}': int(n) for (a, o), n in alfa.items()})
