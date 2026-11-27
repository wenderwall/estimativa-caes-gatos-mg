"""Monta a base mestre (853 municípios x 8 anos): cães do anexo federal + gatos e população das planilhas estaduais."""
import pandas as pd
from parametros import P
fed = pd.read_csv('federal_long.csv'); est = pd.read_csv('estadual_long.csv')
cols = ['cod6', 'ano', 'cod7', 'municipio_est', 'regional', 'pop_residente', 'ano_ref_pop', 'caes_meta', 'caes_tot',
        'gatos_meta', 'gatos_urb', 'gatos_rur', 'gatos_tot']
b = fed.merge(est[cols], on=['cod6', 'ano'], how='left', validate='one_to_one')
b = b.rename(columns={'municipio_fed': 'municipio', 'caes_vac_fed': 'caes_vac', 'caes_meta_fed': 'caes_meta',
                      'cobertura_fed': 'caes_cobertura_adm', 'caes_meta': 'caes_meta_est', 'caes_tot': 'caes_vac_est',
                      'gatos_tot': 'gatos_vac_total', 'gatos_meta': 'gatos_meta_est'})
b['flag_ano_atipico'] = b.ano.isin(P['anos']['atipicos'])
b = b.sort_values(['cod6', 'ano'])
b.to_csv('base_mestre_reconstruida.csv', index=False)
print(b.shape, b.cod6.nunique(), b.gatos_vac_total.isna().groupby(b.ano).sum().to_dict())
