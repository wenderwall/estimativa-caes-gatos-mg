"""Leitura das fontes primárias da base: anexo federal (cães) e planilhas resvacob (SES-MG).
Gera federal_long.csv (853 x 8) e estadual_long.csv (853 x 8), mapeando colunas pelo cabeçalho.
Versão 2.2.0: aceita o código do município com seis dígitos (Coronel Murta, Estrela do Indaiá e Três Pontas aparecem
assim em todas as planilhas estaduais) e completa o dígito verificador do IBGE; grava leitura_qc.json com a cobertura
por ano, os municípios do anexo federal sem registro estadual, os códigos completados e as linhas iniciadas por número
que não foram reconhecidas como município, para os alarmes de atualizar.py."""
import os, glob, re, json
import pandas as pd, xlrd
from parametros import P, pasta_fontes, anos_campanha

A = pasta_fontes()   # pasta com as fontes primárias (FONTES_DIR ou fontes.pasta em parametros.json)

def achar(padrao):
    achados = sorted(glob.glob(os.path.join(A, padrao)))
    if not achados:
        raise SystemExit(f'fonte não encontrada: {padrao} em {A}. Confira a pasta e o padrão em parametros.json.')
    return achados[0]

def federal():
    f = achar(P['fontes']['federal_arquivo'])
    d = pd.read_excel(f, sheet_name=P['fontes']['federal_aba'])
    d.columns = [c.strip() for c in d.columns]
    d = d.rename(columns={'cod': 'cod6', 'Municipio': 'municipio_fed', 'Cães - meta': 'caes_meta_fed',
                          'Cães - vacinados': 'caes_vac_fed', 'Cobertura': 'cobertura_fed'})
    return d[['ano', 'cod6', 'uf', 'municipio_fed', 'caes_meta_fed', 'caes_vac_fed', 'cobertura_fed']]

CAMPOS = {  # nome: (chaves obrigatórias, exclusões)
    'pop_residente': (('população', 'residente'), ()),
    'caes_pop_ref135': (('canina (13',), ()),
    'caes_meta': (('canina', 'a vacinar'), ()),
    'caes_urb': (('cães vacinados', 'urban'), ()),
    'caes_rur': (('cães vacinados', 'rural'), ()),
    'caes_tot': (('cães vacinados', 'total'), ()),
    'caes_cob': (('cobertura', 'canina'), ()),
    'gatos_pop_ref10': (('felina (10',), ()),
    'gatos_meta': (('felina', 'a vacinar'), ()),
    'gatos_urb': (('gatos vacinados', 'urban'), ()),
    'gatos_rur': (('gatos vacinados', 'rural'), ()),
    'gatos_tot': (('gatos vacinados', 'total'), ()),
    'gatos_cob': (('cobertura', 'felina'), ()),
}

def dv_ibge(c6):
    """Dígito verificador do código de município do IBGE (pesos 1-2-1-2-1-2, soma dos algarismos)."""
    s = sum((int(d) * w) // 10 + (int(d) * w) % 10 for d, w in zip(str(c6), (1, 2, 1, 2, 1, 2)))
    return (10 - s % 10) % 10

def num(x):
    if isinstance(x, (int, float)) and x != '':
        return float(x)
    s = str(x).strip().replace('.', '').replace(',', '.')
    try:
        return float(s)
    except ValueError:
        return None

def estadual():
    linhas, faltas, completados, nao_reconhecidas = [], [], [], []
    for ano in anos_campanha():
        f = achar(P['fontes']['estadual_padrao'].format(ano=ano))
        b = xlrd.open_workbook(f)
        for s in b.sheets():
            h = next(r for r in range(min(12, s.nrows)) if any('Vacinad' in str(c.value) for c in s.row(r)))
            top = [str(c.value).strip() for c in s.row(h)]
            sub = [str(c.value).strip() for c in s.row(h + 1)]
            marca = [str(c.value).strip() for c in s.row(h - 1)]
            ff, last = [], ''
            for x in top:
                last = x if x else last
                ff.append(last)
            lab = [f'{a} | {b2}'.lower() for a, b2 in zip(ff, sub)]
            idx = {}
            for k, (keys, excl) in CAMPOS.items():
                i = next((i for i, x in enumerate(lab) if all(t in x for t in keys) and not any(e in x for e in excl)), None)
                idx[k] = i
                if i is None:
                    faltas.append((ano, s.name, k))
            ip = idx['pop_residente']
            ano_ref_pop = marca[ip] if ip is not None and ip < len(marca) else ''
            regional = str(s.cell_value(h - 2, 0)).strip()
            for r in range(h + 2, s.nrows):
                v = str(s.cell_value(r, 0)).strip()
                m = re.match(r'^(\d{6,7})\s+(.*)$', v)
                if not m:
                    if re.match(r'^\d', v):
                        nao_reconhecidas.append((ano, s.name, r + 1, v[:60]))
                    continue
                cod = m.group(1)
                if len(cod) == 6:            # código sem o dígito verificador: completa pelo algoritmo do IBGE
                    cod += str(dv_ibge(cod))
                    completados.append((ano, s.name, r + 1, m.group(2).strip(), int(cod)))
                row = dict(ano=ano, cod7=int(cod), municipio_est=m.group(2).strip(), regional=regional,
                           aba=s.name, ano_ref_pop=ano_ref_pop)
                for k, i in idx.items():
                    row[k] = num(s.cell_value(r, i)) if i is not None else None
                linhas.append(row)
    e = pd.DataFrame(linhas)
    e['cod6'] = e['cod7'] // 10
    return e, faltas, completados, nao_reconhecidas

if __name__ == '__main__':
    fed = federal()
    fed.to_csv('federal_long.csv', index=False)
    est, faltas, completados, nao_rec = estadual()
    est.to_csv('estadual_long.csv', index=False)
    fed_cod = set(fed.cod6)
    qc = {'municipios_federais': len(fed_cod),
          'municipios_estaduais_por_ano': {str(a): int(n) for a, n in est.groupby('ano').cod6.nunique().items()},
          'ausentes_estadual': {str(a): sorted(fed[(fed.ano == a) & ~fed.cod6.isin(set(est[est.ano == a].cod6))].municipio_fed.unique().tolist())
                                for a in sorted(fed.ano.unique())},
          'codigos_completados': sorted({(c[3], c[4]) for c in completados}),
          'linhas_nao_reconhecidas': nao_rec}
    with open('leitura_qc.json', 'w', encoding='utf-8') as fq:
        json.dump(qc, fq, ensure_ascii=False, indent=1)
    print('federal', fed.shape, fed.cod6.nunique(), sorted(fed.ano.unique()))
    print('estadual', est.shape, est.cod6.nunique(), est.groupby('ano').cod6.nunique().to_dict())
    print('duplicatas estadual (cod6, ano):', est.duplicated(['cod6', 'ano']).sum())
    print('códigos de seis dígitos completados:', sorted({c[3] for c in completados}), '| linhas iniciadas por número não reconhecidas:', len(nao_rec))
    print('campos não localizados:', len(faltas), sorted(set((a, k) for a, _, k in faltas)))
