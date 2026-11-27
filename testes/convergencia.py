"""Compara o motor em JavaScript (extraído do index.html e executado no Chromium) com o motor em Python
(numpy e scipy), ambos com 2 milhões de sorteios, para separar erro de implementação de erro de simulação.
Uso: python testes/convergencia.py"""
import json, os, pathlib
import numpy as np, pandas as pd
from scipy import stats
from playwright.sync_api import sync_playwright
RAIZ = pathlib.Path(__file__).resolve().parent.parent
c = pd.read_csv(RAIZ / 'interface' / 'base_consulta.csv', dtype={'cod6': str, 'cod7': str})
CC, CC_SE = 0.855, (0.867 - 0.842) / 3.92; CG, CG_SE = 0.673, (0.698 - 0.647) / 3.92
N = 2_000_000; rng = np.random.default_rng(2026)
# razão de apoio nas coberturas padrão, com a precisão integral dos metadados (versão 2.1.1); a coluna da base é arredondada
_imp = json.loads((RAIZ / 'interface' / 'metadados.json').read_text(encoding='utf-8')).get('imputacao', {})
def py(m):
    vc = np.clip(m.caes_vac_media + stats.t.rvs(max(m.caes_n_anos - 1, 1), size=N, random_state=rng) * m.caes_vac_se, 1, None)
    nc = vc / np.clip(rng.normal(CC, CC_SE, N), .40, 1)
    if m.gatos_origem == 'dado_municipal':
        vg = np.clip(m.gatos_vac_media + stats.t.rvs(max(m.gatos_n_anos - 1, 1), size=N, random_state=rng) * m.gatos_vac_se, 1, None)
        ng = vg / np.clip(rng.normal(CG, CG_SE, N), .40, 1)
    else:
        ng = nc * _imp.get('razao_apoio_padrao', m.razao_apoio_gato)
    q = lambda a: [float(np.percentile(a, x)) for x in (50, 2.5, 97.5)]
    return {'caes': q(nc), 'gatos': q(ng)}
alvos = ['3137601', '3106200', '3100104', '3169406', '3124708', c.loc[c.gatos_n_anos == 5, 'cod7'].iloc[0]]
difs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('NAVEGADOR_EXECUTAVEL') or None); pg = b.new_page(); pg.goto((RAIZ / 'interface' / 'index.html').as_uri()); pg.wait_for_timeout(1000)
    for cod in alvos:
        m = c[c.cod7 == cod].iloc[0]
        js = pg.evaluate(f"(() => {{ const m = motor.estado.porCod.get('{cod}'); const r = motor.simular(m, motor.PADRAO, {N}); return {{caes: [r.caes.med, r.caes.p025, r.caes.p975], gatos: [r.gatos.med, r.gatos.p025, r.gatos.p975]}}; }})()")
        pr = py(m)
        for esp in ('caes', 'gatos'):
            d = [100 * (a / b_ - 1) for a, b_ in zip(js[esp], pr[esp])]; difs += [abs(x) for x in d]
            print(f"{m.municipio[:20]:20s} {esp:5s} | JS {js[esp][0]:10.1f} {js[esp][1]:10.1f} {js[esp][2]:10.1f} | Python {pr[esp][0]:10.1f} {pr[esp][1]:10.1f} {pr[esp][2]:10.1f} | diferença % {d[0]:+.2f} {d[1]:+.2f} {d[2]:+.2f}")
    b.close()
print(f'{len(difs)} grandezas; até 0,10% em {sum(x <= 0.10 for x in difs)}; maior diferença {max(difs):.2f}%')
