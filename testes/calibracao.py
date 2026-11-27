"""Erro de Monte Carlo da base gravada (Python, 10 mil sorteios) e do navegador (JavaScript, 10 mil
sorteios) em relação a valores quase convergidos (Python, 400 mil sorteios), nos 853 municípios."""
import json, os, pathlib, numpy as np, pandas as pd
RAIZ = pathlib.Path(__file__).resolve().parent.parent
from scipy import stats
from playwright.sync_api import sync_playwright
c = pd.read_csv(RAIZ / 'interface' / 'base_consulta.csv', dtype={'cod6': str, 'cod7': str})
CC, CC_SE = 0.855, (0.867 - 0.842) / 3.92; CG, CG_SE = 0.673, (0.698 - 0.647) / 3.92
N = 400_000; rng = np.random.default_rng(99)
# razão de apoio nas coberturas padrão, com a precisão integral dos metadados (versão 2.1.1); a coluna da base é arredondada
_imp = json.loads((RAIZ / 'interface' / 'metadados.json').read_text(encoding='utf-8')).get('imputacao', {})
conv = {}
for m in c.itertuples():
    nc = np.clip(m.caes_vac_media + stats.t.rvs(max(m.caes_n_anos - 1, 1), size=N, random_state=rng) * m.caes_vac_se, 1, None) / np.clip(rng.normal(CC, CC_SE, N), .4, 1)
    if m.gatos_origem == 'dado_municipal':
        ng = np.clip(m.gatos_vac_media + stats.t.rvs(max(m.gatos_n_anos - 1, 1), size=N, random_state=rng) * m.gatos_vac_se, 1, None) / np.clip(rng.normal(CG, CG_SE, N), .4, 1)
    else: ng = nc * _imp.get('razao_apoio_padrao', m.razao_apoio_gato)
    conv[m.cod7] = {'caes': np.percentile(nc, [50, 2.5, 97.5]).tolist(), 'gatos': np.percentile(ng, [50, 2.5, 97.5]).tolist()}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('NAVEGADOR_EXECUTAVEL') or None); pg = b.new_page(); pg.goto((RAIZ / 'interface' / 'index.html').as_uri()); pg.wait_for_timeout(1000)
    js = pg.evaluate("""(() => { const o = {}; for (const m of motor.estado.linhas) { const r = motor.simular(m, motor.PADRAO, 10000, false, true);
        o[m.cod7] = { caes: [r.caes.med, r.caes.p025, r.caes.p975], gatos: [r.gatos.med, r.gatos.p025, r.gatos.p975],
                      ep_caes: [r.caes.ep.med, r.caes.ep.p025, r.caes.ep.p975], ep_gatos: [r.gatos.ep.med, r.gatos.ep.p025, r.gatos.ep.p975] }; } return o; })()""")
    b.close()
linhas = []
for m in c.itertuples():
    for esp in ('caes', 'gatos'):
        for i, q in enumerate(('med', 'p025', 'p975')):
            cv = conv[m.cod7][esp][i]; csv = getattr(m, f'pop_{esp}_{q}'); j = js[m.cod7][esp][i]; ep = js[m.cod7]['ep_' + esp][i]
            linhas.append(dict(cod7=m.cod7, esp=esp, q=q, conv=cv, d_csv=csv / cv - 1, d_js=j / cv - 1, z_js=(j - cv) / ep if ep > 0 else np.nan))
d = pd.DataFrame(linhas)
r = d.groupby(['esp', 'q']).agg(vies_csv=('d_csv', 'mean'), dp_csv=('d_csv', 'std'), max_csv=('d_csv', lambda x: x.abs().max()),
                                vies_js=('d_js', 'mean'), dp_js=('d_js', 'std'), max_js=('d_js', lambda x: x.abs().max()), dp_z_js=('z_js', 'std'))
pd.set_option('display.width', 200)
print((r * [100, 100, 100, 100, 100, 100, 1]).round(3).to_string())
print('\ndesvio padronizado do navegador (deveria ter DP próximo de 1 se o erro-padrão estimado for calibrado)')
d.to_csv(RAIZ / 'testes' / 'calibracao_resultado.csv', index=False)
