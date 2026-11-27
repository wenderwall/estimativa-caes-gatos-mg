#!/usr/bin/env python3
"""Atualiza a ferramenta a partir das fontes primárias: bases, metadados e interface.

Uso:
  python atualizar.py                 refaz bases, metadados e interface (index.html)
  python atualizar.py --dissertacao   também refaz as saídas auxiliares em Python do Capítulo 6 e do Apêndice B
                                      da dissertação (série 2018–2025), para comparação; a análise oficial da
                                      dissertação foi executada no Stata (pacote analise_stata)
  python atualizar.py --testes        ao final, roda a bateria de testes da interface (requer Playwright)

Os parâmetros (anos, coberturas, sorteios, levantamentos de confronto, versão e textos) ficam em parametros.json.
O roteiro da atualização anual está em docs/ATUALIZACAO.md."""
import argparse, json, os, pathlib, shutil, subprocess, sys, re
from decimal import Decimal, ROUND_HALF_UP
import pandas as pd

RAIZ = pathlib.Path(__file__).resolve().parent
ROTINA, DADOS, INTERFACE = RAIZ / 'rotina_python', RAIZ / 'dados', RAIZ / 'interface'
ARQ_PARAM = RAIZ / 'parametros.json'
P = json.loads(ARQ_PARAM.read_text(encoding='utf-8'))
sys.path.insert(0, str(ROTINA))
os.environ['PARAMETROS'] = str(ARQ_PARAM)
from parametros import pasta_fontes          # noqa: E402  (lê o mesmo parametros.json)

PRODUTO = ['le_fontes.py', 'monta_base.py', 'corrige_base.py', 'exporta_base_consulta.py', 'classifica_divergencias.py']
DISSERTACAO = [('tabelas_apB.py',), ('gera_apB_v2.py', 'apB.md'), ('resultados.py',), ('sensibilidade_mesmo_ano.py',), ('razoes_fixas.py',), ('figura_confrontos.py', 'figura2_confrontos.png'), ('gera_c6.py', 'c6.md')]


def rodar(script, *args):
    env = dict(os.environ, PARAMETROS=str(ARQ_PARAM), FONTES_DIR=pasta_fontes())
    r = subprocess.run([sys.executable, str(ROTINA / script), *args], cwd=DADOS, env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:], sep='\n')
        raise SystemExit(f'Falha em {script}. Corrija o problema indicado acima e rode de novo.')
    linhas = [l for l in r.stdout.strip().splitlines() if l.strip()]
    print(f'  {script}: {linhas[-1][:150] if linhas else "ok"}')


PARTICULAS = {'de', 'da', 'do', 'das', 'dos', 'e', 'del'}


def nome_proprio(s):
    """Mesma conversão da interface: 'BELO HORIZONTE' -> 'Belo Horizonte'; "OLHOS-D'ÁGUA" -> "Olhos-d'Água"."""
    def parte(p, j):
        if p.startswith("d'"):
            return "d'" + p[2:3].upper() + p[3:]
        return p if (j > 0 and p in PARTICULAS) else p[:1].upper() + p[1:]
    return ' '.join(w if (i > 0 and w in PARTICULAS) else '-'.join(parte(p, j) for j, p in enumerate(w.split('-')))
                    for i, w in enumerate(s.lower().split(' ')))


def inteiro(x):
    return int(Decimal(str(abs(x))).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def anos_texto(anos):
    """[2018, 2021, ..., 2025] -> 'de 2018 e de 2021 a 2025'; dois anos seguidos ficam 'de 2019 e de 2020'."""
    anos, grupos = sorted(anos), []
    for a in anos:
        if grupos and a == grupos[-1][-1] + 1:
            grupos[-1].append(a)
        else:
            grupos.append([a])
    partes = []
    for g in grupos:
        if len(g) >= 3:
            partes.append(f'de {g[0]} a {g[-1]}')
        else:
            partes.extend(f'de {a}' for a in g)
    return partes[0] if len(partes) == 1 else ', '.join(partes[:-1]) + ' e ' + partes[-1]


def confrontos(base):
    """Erros das estimativas e razões entre vacinados e levantados nos levantamentos de parametros.json."""
    det = []
    for lv in P['levantamentos']:
        m = base[base.cod7 == lv['cod7']]
        if m.empty:
            continue
        m = m.iloc[0]
        det.append({'municipio': lv['municipio'], 'rotulo': lv['rotulo'],
                    'erro_caes': m.pop_caes_med / lv['caes'] - 1, 'erro_gatos': m.pop_gatos_med / lv['gatos'] - 1,
                    'razao_caes': m.caes_vac_media / lv['caes'], 'razao_gatos': m.gatos_vac_media / lv['gatos']})
    if not det:
        return None
    nomes = list(dict.fromkeys(nome_proprio(d['municipio']) for d in det))
    out = {'detalhe': det, 'municipios_texto': nomes[0] if len(nomes) == 1 else ', '.join(nomes[:-1]) + ' e ' + nomes[-1]}
    for esp in ('caes', 'gatos'):
        erros = [d['erro_' + esp] for d in det]; razoes = [d['razao_' + esp] for d in det]
        abs_ = sorted(inteiro(100 * e) for e in erros)
        out[esp] = {'todos_negativos': all(e < 0 for e in erros), 'todos_positivos': all(e > 0 for e in erros),
                    'min_abs': abs_[0], 'max_abs': abs_[-1],
                    'min': round(100 * min(erros), 1), 'max': round(100 * max(erros), 1),
                    'razao_min': inteiro(100 * min(razoes)), 'razao_max': inteiro(100 * max(razoes))}
    return out


def br(x, casas=0, sinal=False):
    """Número no formato brasileiro: 1.234,5; com sinal explícito, +1,2 ou −1,2."""
    t = f'{abs(x):,.{casas}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return (('+' if x > 0 else '−' if x < 0 else '') if sinal else ('−' if x < 0 else '')) + t


def alertas(base):
    """Alertas de registro por município (código de sete dígitos): divergências entre as fontes sem mecanismo
    identificado (divergencias.csv) e alertas documentados em parametros.json (textos.alertas_registro)."""
    out = {}
    d = pd.read_csv(DADOS / 'divergencias.csv', dtype={'cod6': str, 'cod7': str})
    for r in d[d.classe == 'sem mecanismo identificado'].itertuples():
        texto = (f'Em {r.ano}, o número de cães vacinados da fonte federal ({br(r.caes_vac_fed)}) divergiu do da planilha estadual '
                 f'({br(r.caes_vac_est)}) sem mecanismo de erro identificado, e adotou-se o valor estadual pela regra geral; '
                 f'com o valor federal, a média canina dos anos de referência variaria {br(r.variacao_pct, 1, True)}%. '
                 'Confira o registro com os órgãos gestores antes de uso decisório.')
        out.setdefault(r.cod7, []).append({'especie': 'cães', 'origem': 'divergência entre as fontes', 'texto': texto})
    for a in P['textos'].get('alertas_registro', []):
        assert a['cod7'] in set(base.cod7), f"alerta para código inexistente: {a['cod7']}"
        item = {'especie': a['especie'], 'origem': 'fonte municipal', 'texto': a['texto']}
        if a.get('referencia'):
            item['referencia'] = a['referencia']
        out.setdefault(a['cod7'], []).append(item)
    return dict(sorted(out.items()))


def metadados(base, mestre):
    sub = mestre[mestre.caes_fonte != 'federal'].groupby('ano').size()
    return {'ferramenta': P['ferramenta'], 'base': dict(P['base'], n_municipios=int(len(base))), 'motor': P['motor'],
            'anos': {'referencia': P['anos']['referencia'], 'referencia_texto': anos_texto(P['anos']['referencia']),
                     'atipicos': P['anos']['atipicos'], 'atipicos_texto': anos_texto(P['anos']['atipicos']),
                     'periodo_texto': f"de {P['anos']['primeiro']} a {P['anos']['ultimo']}"},
            'substituicoes_por_ano': {str(k): int(v) for k, v in sub.items()},
            'confrontos': confrontos(base), 'alertas': alertas(base),
            'imputacao': json.loads((DADOS / 'razao_apoio.json').read_text(encoding='utf-8')), 'textos': P['textos']}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dissertacao', action='store_true', help='refaz também as saídas auxiliares em Python do Capítulo 6 e do Apêndice B, para comparação (a análise oficial da dissertação é a do Stata)')
    ap.add_argument('--testes', action='store_true', help='roda a bateria de testes da interface ao final')
    a = ap.parse_args()
    DADOS.mkdir(exist_ok=True)
    print(f"Ferramenta {P['ferramenta']['versao']} | {P['base']['rotulo']} | fontes em {pasta_fontes()}")
    print('1. Bases')
    for s in PRODUTO:
        rodar(s)
    base = pd.read_csv(DADOS / P['base']['arquivo'], dtype={'cod6': str, 'cod7': str})
    mestre = pd.read_csv(DADOS / 'base_mestre_corrigida.csv')
    print('2. Controle de qualidade')
    qc = json.loads((DADOS / 'leitura_qc.json').read_text(encoding='utf-8'))
    for ano, faltam in qc['ausentes_estadual'].items():
        if faltam:
            print(f'  ATENÇÃO: {len(faltam)} município(s) do anexo federal sem registro nas planilhas estaduais de {ano}: {", ".join(faltam)}. '
                  'Abra as planilhas e confira o código desses municípios antes de publicar.')
    if qc['linhas_nao_reconhecidas']:
        print(f"  ATENÇÃO: {len(qc['linhas_nao_reconhecidas'])} linha(s) das planilhas estaduais começam por número e não foram lidas "
              f"como município (dados/leitura_qc.json): {qc['linhas_nao_reconhecidas'][:3]}")
    if qc['codigos_completados']:
        print('  códigos de seis dígitos completados pelo dígito verificador:', '; '.join(f'{n} ({c})' for n, c in qc['codigos_completados']))
    sub = mestre[mestre.caes_fonte != 'federal'].groupby(['ano', 'caes_fonte']).size()
    print('  registros caninos substituídos ou anulados, por ano:', {f'{a}: {f}': int(n) for (a, f), n in sub.items()})
    for ano, n in mestre[mestre.caes_fonte != 'federal'].groupby('ano').size().items():
        if n > 50:
            print(f'  ATENÇÃO: {n} registros divergentes em {ano}. Examine a série antes de publicar (docs/ATUALIZACAO.md, passo 4).')
    dv = pd.read_csv(DADOS / 'divergencias.csv')
    print('  classes das divergências, por ano:', {f'{a}: {c}': int(n) for (a, c), n in dv.groupby(['ano', 'classe']).size().items()})
    for ano, n in dv[dv.classe == 'deslocamento'].groupby('ano').size().items():
        print(f'  ATENÇÃO: {n} valores federais de {ano} reproduzem o valor estadual do município seguinte (deslocamento de linhas; dados/divergencias.csv).')
    if len(base) != 853:
        print(f'  ATENÇÃO: a base tem {len(base)} municípios; Minas Gerais tem 853.')
    print('3. Interface')
    meta = metadados(base, mestre)
    (INTERFACE / 'metadados.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    modelo = INTERFACE / 'index_modelo.html'  # o modelo guarda os metadados da última versão gerada
    js = json.dumps(meta, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = modelo.read_text(encoding='utf-8')
    novo = re.sub(r'(<script type="application/json" id="metadados-embutidos">)(.*?)(</script>)', lambda g: g.group(1) + js + g.group(3), html, count=1, flags=re.S)
    if novo != html:
        modelo.write_text(novo, encoding='utf-8')
    shutil.copy2(DADOS / P['base']['arquivo'], INTERFACE / 'base_consulta.csv')
    r = subprocess.run([sys.executable, str(INTERFACE / 'monta_index.py')], cwd=INTERFACE, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr); raise SystemExit('Falha ao montar index.html.')
    print('  ' + r.stdout.strip())
    if a.dissertacao:
        print('4. Saídas auxiliares em Python do Capítulo 6 e do Apêndice B (comparação)')
        for s in DISSERTACAO:
            rodar(*s)
    if a.testes:
        print('5. Testes da interface')
        subprocess.run([sys.executable, str(RAIZ / 'testes' / 'teste_completo.py')], check=True)
    print('Concluído. Abra interface/index.html no navegador e registre a versão em CHANGELOG.md.')


if __name__ == '__main__':
    main()
