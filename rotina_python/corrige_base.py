"""Base mestre corrigida: aplica a regra de divergência (anos de referência) e regenera a base de consulta.
Unidades fixas de castração equivalentes (versão 2.1.0): cenário anual de esforço ÷ (capacidade diária × dias de
funcionamento no ano), com 24 cirurgias por dia e 264 dias no padrão (Minas Gerais, 2019); substitui o indicador de
capacidade das versões anteriores (vagas_cata_med).
Razão de apoio (versão 2.1.1): grava razao_apoio.json com a mediana das razões entre gatos e cães vacinados, em
precisão integral, para que a interface recalcule a razão com as coberturas adotadas pelo usuário, como a análise
de sensibilidade em Stata (Tabela 6 da dissertação); a coluna razao_apoio_gato da base guarda o valor padrão arredondado.
Regra: cães = anexo federal; nos anos de referência em que o federal diverge do estadual, adota-se o estadual.
Correções pontuais documentadas em parametros.json (nenhuma desde a versão 2.2.0: o registro de 2022 de Estrela do Indaiá,
antes anulado por falta de fonte estadual, passou à regra geral quando a leitura reconheceu o código de seis dígitos).
Razão de apoio: recurso de reserva para município com menos de dois anos de registro felino; na base v8, nenhum a usa.
População de referência: média das populações estaduais dos anos de referência, descartados valores deslocados
(desvio > 30% da mediana do próprio município nas planilhas de 2018 a 2023)."""
import os, glob, json
import numpy as np, pandas as pd
from scipy import stats
from parametros import P, pasta_fontes, cobertura
REF = P['anos']['referencia']
b = pd.read_csv('base_mestre_reconstruida.csv')
b['caes_vac_fed'] = b['caes_vac']
div = b.ano.isin(REF) & b.caes_vac_est.notna() & (b.caes_vac_fed != b.caes_vac_est)
b['caes_fonte'] = np.where(div, 'estadual (divergência)', 'federal')
b.loc[div, 'caes_vac'] = b.loc[div, 'caes_vac_est']
perd = pd.Series(False, index=b.index)
for c in P['correcoes_pontuais']:                 # correções documentadas caso a caso
    if c['acao'] == 'ausente':
        perd |= (b.municipio == c['municipio']) & (b.ano == c['ano'])
b.loc[perd, 'caes_vac'] = np.nan; b.loc[perd, 'caes_fonte'] = 'ausente (valor federal deslocado)'
# população: sinaliza valores deslocados
est_anos = b.ano <= P['anos']['populacao_estimada_ate']   # planilhas com população estimada; as seguintes trazem a do Censo
med = b[est_anos].groupby('cod6').pop_residente.median()
b['flag_pop_deslocada'] = est_anos & ((b.pop_residente - b.cod6.map(med)).abs() / b.cod6.map(med) > 0.30)
b.to_csv('base_mestre_corrigida.csv', index=False)
print('registros substituídos pelo estadual:', div.sum(), b[div].groupby('ano').size().to_dict(), '| ausente:', perd.sum())
print('valores de população sinalizados:', b.flag_pop_deslocada.sum(), b[b.flag_pop_deslocada].groupby('ano').size().to_dict(),
      '| municípios:', b[b.flag_pop_deslocada].cod6.nunique())

# ---------------- motor (mesma lógica e semente de motor_estimativa.py) ----------------
(CC, CC_SE), (CG, CG_SE) = cobertura('caes'), cobertura('gatos')
N = P['motor']['sorteios']; RNG = np.random.default_rng(P['motor']['semente'])
COB_MIN, COB_MAX = P['motor']['truncamento_cobertura']
TAXA, CAP, UTEIS = P['motor']['taxa_esterilizacao'], P['motor']['capacidade_diaria'], P['motor']['dias_uteis']
UNIDADE = CAP * UTEIS          # cirurgias por ano de uma unidade fixa de castração (24 x 264 = 6.336 no padrão)
def ms(vals):
    v = np.array([x for x in vals if pd.notna(x) and x > 0], float); n = len(v)
    if n == 0: return np.nan, np.nan, 0
    if n == 1: return v[0], v[0] * .2, 1
    return v.mean(), v.std(ddof=1) / np.sqrt(n), n
def mc(m, se, n, mu, s):
    if np.isnan(m) or n == 0: return None
    vac = np.clip(m + stats.t.rvs(max(n - 1, 1), size=N, random_state=RNG) * se, 1, None)
    return vac / np.clip(RNG.normal(mu, s, N), COB_MIN, COB_MAX)
r = lambda d: (np.nan,) * 3 if d is None else (np.median(d), np.percentile(d, 2.5), np.percentile(d, 97.5))
nb = b[b.ano.isin(REF)]
rd = nb.groupby('cod6').agg(d=('caes_vac', 'mean'), g=('gatos_vac_total', 'mean')).dropna(); rd = rd[rd.d > 0]
medr = float((rd.g / rd.d).median())             # mediana das razões entre gatos e cães vacinados
apoio = medr * (CC / CG)                         # razão de apoio nas coberturas padrão
L = []
for cod, g in nb.groupby('cod6'):
    md, sd, nd = ms(g.caes_vac); dd = mc(md, sd, nd, CC, CC_SE)
    mg, sg, ng = ms(g.gatos_vac_total)
    if ng >= 2: dg = mc(mg, sg, ng, CG, CG_SE); orig = 'dado_municipal'
    else: dg = dd * apoio; orig = 'razao_apoio'
    tot = dd + dg; meta = tot * TAXA; unid = meta / UNIDADE
    pv = g.loc[~g.flag_pop_deslocada, 'pop_residente'].dropna()
    L.append(dict(cod6=cod, cod7=g.cod7.dropna().iloc[0] if g.cod7.notna().any() else np.nan, municipio=g.municipio.iloc[0],
                  caes_vac_media=md, caes_vac_se=sd, caes_n_anos=nd,
                  gatos_vac_media=mg if ng else np.nan, gatos_vac_se=sg if ng else np.nan, gatos_n_anos=ng, gatos_origem=orig,
                  razao_apoio_gato=round(apoio, 3),
                  pop_humana_base=round(pv.mean()) if len(pv) else np.nan,
                  pop_humana_atual=g.loc[g.ano == P['anos']['populacao_atual'], 'pop_residente'].iloc[0],
                  pop_caes_med=r(dd)[0], pop_caes_ic_inf=r(dd)[1], pop_caes_ic_sup=r(dd)[2],
                  pop_gatos_med=r(dg)[0], pop_gatos_ic_inf=r(dg)[1], pop_gatos_ic_sup=r(dg)[2],
                  meta_castr_ano_med=r(meta)[0], unid_castracao_equiv_med=r(unid)[0]))
out = pd.DataFrame(L)
COLS = ['cod6', 'cod7', 'municipio', 'caes_vac_media', 'caes_vac_se', 'caes_n_anos', 'gatos_vac_media', 'gatos_vac_se', 'gatos_n_anos', 'gatos_origem',
        'razao_apoio_gato', 'pop_humana_base', 'pop_humana_atual', 'pop_caes_med', 'pop_caes_ic_inf', 'pop_caes_ic_sup', 'pop_gatos_med', 'pop_gatos_ic_inf',
        'pop_gatos_ic_sup', 'meta_castr_ano_med', 'unid_castracao_equiv_med']
ORIG = sorted(glob.glob(os.path.join(pasta_fontes(), P['fontes']['base_original'])))   # base de consulta original (v4), se disponível
if ORIG:
    app = pd.read_csv(ORIG[0])
    out = out.set_index('cod6').loc[app.cod6].reset_index()      # mesma ordem de linhas da base original
else:
    app = pd.DataFrame(columns=COLS)
    out = out.sort_values('cod6').reset_index(drop=True)
for c in ['caes_vac_media', 'caes_vac_se', 'gatos_vac_media', 'gatos_vac_se'] + [c for c in out.columns if c.startswith(('pop_caes', 'pop_gatos', 'meta_'))]:
    out[c] = out[c].round(1)
out['unid_castracao_equiv_med'] = out['unid_castracao_equiv_med'].round(3)   # unidades fixas: frações pequenas, três casas
out = out[COLS]
out.to_csv('dados_municipios_app_corrigido.csv', index=False)
with open('razao_apoio.json', 'w', encoding='utf-8') as f:
    json.dump({'regra': 'gatos = cães × razao_vacinados_gato_cao × (cobertura canina ÷ cobertura felina adotadas)',
               'razao_vacinados_gato_cao': medr, 'razao_apoio_padrao': apoio, 'cobertura_caes': CC, 'cobertura_gatos': CG,
               'municipios': sorted(out.loc[out.gatos_origem == 'razao_apoio', 'municipio'])}, f, ensure_ascii=False, indent=1)
    f.write('\n')
iguais = [c for c in COLS if c in app.columns]
print('razão de apoio:', round(apoio, 4), '| mediana das razões de vacinados:', round(medr, 6), '| colunas da base original mantidas:', len(iguais), 'de', len(COLS),
      '| nova: unid_castracao_equiv_med (antes vagas_cata_med)', out.shape)
