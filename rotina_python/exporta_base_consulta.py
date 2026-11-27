"""Exporta a base de consulta da ferramenta (versão 8, ferramenta 2.2.0) a partir de dados_municipios_app_corrigido.csv.
- renomeia as variáveis de nome herdado (pop_humana_atual, *_ic_inf/_ic_sup);
- mantém unid_castracao_equiv_med, que na versão 2.1.0 substituiu ind_capacidade_cirurgica_med (antes vagas_cata_med);
- grava cod7 como texto; o dígito verificador do IBGE reproduz 845 dos 850 códigos de sete dígitos das planilhas
  estaduais (exceções mantidas como informadas: 3117836, 3128259, 3144658, 3152131 e 3161103) e completa, desde a
  versão 2.2.0, os três que as planilhas trazem com seis dígitos (Coronel Murta, Estrela do Indaiá e Três Pontas);
- acrescenta a classificação analítica do porte da UVZ pela população residente de 2022 (Brasil, 2017a).
Uso: python exporta_base_consulta.py [entrada.csv] [saida.csv]"""
import sys
import pandas as pd
from parametros import P

ENT = sys.argv[1] if len(sys.argv) > 1 else 'dados_municipios_app_corrigido.csv'
SAI = sys.argv[2] if len(sys.argv) > 2 else P['base']['arquivo']
NOMES = {'pop_humana_atual': 'pop_humana_2022', 'pop_caes_ic_inf': 'pop_caes_p025', 'pop_caes_ic_sup': 'pop_caes_p975',
         'pop_gatos_ic_inf': 'pop_gatos_p025', 'pop_gatos_ic_sup': 'pop_gatos_p975'}

def dv_ibge(cod6):
    """Dígito verificador do código de município do IBGE (pesos 1-2-1-2-1-2; produtos de dois algarismos somam os algarismos)."""
    s = 0
    for i, d in enumerate(str(int(cod6))):
        p = int(d) * (1 if i % 2 == 0 else 2)
        s += p - 9 if p > 9 else p
    return (10 - s % 10) % 10

def porte(p):
    if pd.isna(p): return ''
    return 'Canil 1' if p <= 30000 else 'Canil 2' if p <= 70000 else 'UVZ 1' if p <= 200000 else 'UVZ 2' if p <= 600000 else 'UVZ 3'

b = pd.read_csv(ENT)
conhecidos = b.cod7.notna()
calc = b.cod6 * 10 + b.cod6.map(dv_ibge)
ok = int((calc[conhecidos] == b.cod7[conhecidos]).sum()); exc = b.loc[conhecidos & (calc != b.cod7), ['cod6', 'municipio', 'cod7']]
print(f'dígito verificador: {ok} de {int(conhecidos.sum())} códigos conhecidos reproduzidos; exceções: {exc.values.tolist()}')
b['cod7'] = b.cod7.where(conhecidos, calc).astype('int64').astype(str)
print('códigos completados:', b.loc[~conhecidos, ['municipio', 'cod7']].values.tolist())
b = b.rename(columns=NOMES)
b['porte_uvz'] = b.pop_humana_2022.map(porte)
b.to_csv(SAI, index=False)
print('gravado', SAI, b.shape, '| portes:', b.porte_uvz.replace('', 'sem população').value_counts().to_dict())
