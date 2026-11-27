# Rotina de cálculo e bases

Este documento descreve as bases geradas pela rotina em Python e a ordem das etapas. Os números se referem à base de consulta v8 (série de 2018 a 2025), das versões 2.2.0 e 2.2.1 da ferramenta. A análise oficial da dissertação foi refeita no Stata sobre essa base (rotinas de análise, versão 6).

## Etapas

`atualizar.py` executa as etapas abaixo, nesta ordem. Os arquivos gerados vão para `dados/`.

1. `le_fontes.py`: lê o anexo federal (cães) e as planilhas da SES-MG (gatos e população). Localiza as colunas estaduais por palavras-chave do cabeçalho, aceita o código do município com seis ou com sete dígitos (seção "Códigos do IBGE") e grava `federal_long.csv`, `estadual_long.csv` e `leitura_qc.json`, com o controle da leitura que `atualizar.py` examina.
2. `monta_base.py`: une as fontes pelo código de seis dígitos e grava `base_mestre_reconstruida.csv`, ainda sem correção.
3. `corrige_base.py`: aplica a regra de divergência e as correções pontuais. Estima as populações por Monte Carlo (semente e número de sorteios em `parametros.json`), calcula o cenário de esforço e as unidades fixas de castração equivalentes e grava `base_mestre_corrigida.csv`, `dados_municipios_app_corrigido.csv` e `razao_apoio.json` (seção "Razão de apoio").
4. `exporta_base_consulta.py`: dá nomes sem ambiguidade às variáveis, completa os códigos do IBGE, classifica o porte da unidade de vigilância e grava a base de consulta (`base_consulta_v8.csv`).
5. `classifica_divergencias.py`: classifica as divergências caninas entre o anexo federal e as planilhas estaduais e grava `divergencias.csv` (seção "Classificação das divergências").
6. **Interface:** `atualizar.py` calcula os metadados (anos, confrontos, versões, textos e alertas de registro), copia a base para `interface/base_consulta.csv` e monta `interface/index.html`.

Com `--dissertacao`, também roda as rotinas auxiliares, que integram apenas o pacote completo entregue ao Programa com a dissertação, e não este repositório, e que que refazem em Python, para comparação, os números e os textos do Capítulo 6 e do Apêndice B da dissertação. A análise oficial da dissertação foi executada no Stata e está documentada no pacote analise_stata; as grandezas simuladas podem diferir entre as implementações.
- `tabelas_apB.py` e `gera_apB_v2.py`: números e texto do Apêndice B;
- `resultados.py`, `sensibilidade_mesmo_ano.py`, `razoes_fixas.py`, `figura_confrontos.py` e `gera_c6.py`: números, figura de confronto e texto do Capítulo 6. A figura exige `matplotlib` e, para sair idêntica byte a byte, a fonte Liberation Serif.

O pacote completo traz ainda duas rotinas de conferência da auditoria da versão 4: `verif_auditoria_v4.py`, que confere os pontos daquela auditoria, e `impacto.py`, que mostra o efeito da correção. Há também `motor_repro.py`, que reproduz o motor original e confere a base com a de consulta original (v4); para isso, emula a leitura anterior à versão 2.2.0, que descartava os três municípios de código com seis dígitos.

## Regra de correção

Para cães, o valor padrão é o do anexo federal. Nos anos de referência, se o valor federal diverge do valor estadual, adota-se o estadual.

Correções caso a caso, documentadas em `parametros.json` (`correcoes_pontuais`), podem anular um registro. Na base v8, não há nenhuma: o registro federal de 2022 de Estrela do Indaiá, que reproduz o estadual de Estrela do Sul e era anulado nas versões anteriores por falta de fonte estadual, passou à regra geral quando a leitura reconheceu o código de seis dígitos do município.

## Classificação das divergências

`classifica_divergencias.py` examina cada registro canino em que o valor federal diverge do estadual, ou que foi anulado por correção pontual, e grava em `divergencias.csv` o ano, os códigos, o município, os dois valores, os valores estaduais do município seguinte nas duas ordens, a classe e, nas divergências sem mecanismo identificado, as médias caninas dos anos de referência com o valor adotado e com o federal e a variação entre elas. As classes são, nesta ordem de precedência:
- **anulado por correção pontual:** registro tratado como ausente por correção documentada em `parametros.json`;
- **deslocamento:** o valor federal reproduz exatamente o valor estadual do município seguinte na ordem do código do IBGE ou na ordem alfabética dos nomes. A chave alfabética decompõe o nome da fonte federal (NFKD), retira os acentos, passa a minúsculas e retira os hífens, preservados os espaços, e ordena byte a byte;
- **diferença inferior a 10%:** diferença relativa ao valor estadual abaixo de 10%;
- **sem mecanismo identificado:** as demais.

Na base v8, as 528 divergências de 2022 distribuem-se em 503 deslocamentos (461 nas duas ordens e 42 só na alfabética), 7 diferenças inferiores a 10% e 18 sem mecanismo identificado. Em 2018, a única divergência, a de Carlos Chagas, não tem mecanismo identificado. Em todas, adotou-se o valor estadual pela regra geral.

Cada divergência sem mecanismo identificado gera, na interface e na minuta, alerta de registro com os dois valores e a variação da média canina que o valor federal produziria. Os alertas documentados a partir de fontes municipais ficam em `parametros.json` (`textos.alertas_registro`), com a referência correspondente, que a minuta acrescenta à lista de referências; na base v8, são os de Patos de Minas (registro felino de 2021) e de Belo Horizonte (série municipal de vacinados). São, ao todo, 21 municípios com alerta. O controle de qualidade de `atualizar.py` informa, por ano, o número de registros de cada classe.

## Razão de apoio

A razão de apoio é recurso de reserva para município com menos de dois anos válidos de registro de gatos vacinados; na base v8, nenhum município a usa. Nas versões anteriores, aplicava-se a Coronel Murta, Estrela do Indaiá e Três Pontas, que a leitura descartava. Quando aplicada, a estimativa felina resulta, em cada sorteio, da estimativa canina multiplicada pela razão: a mediana, entre os municípios com os dois registros, das razões entre as médias de gatos e de cães vacinados nos anos de referência (0,1756 na base v8), multiplicada pelo quociente entre as coberturas canina e felina adotadas. Nas coberturas padrão (0,855 e 0,673), a razão é de 0,2231 gato por cão. A base registra a razão arredondada a três casas em todas as linhas (`razao_apoio_gato`, 0,223). `corrige_base.py` grava a regra, a razão mediana, as coberturas e os municípios a que se aplica, hoje nenhum, em `razao_apoio.json`, que `atualizar.py` incorpora aos metadados da interface (`imputacao`).

Desde a versão 2.1.1, a interface recalcula a razão com as coberturas do painel de premissas, pela mesma regra da análise de sensibilidade em Stata da dissertação (Tabela 6): a estimativa felina imputada responde, assim, à cobertura felina adotada, e não à canina. Nesse caso, a tela e a minuta exibem a razão aplicada, e o método da minuta descreve a regra; a bateria de testes exerce o recurso num registro fictício.

## Unidades fixas de castração equivalentes

Desde a versão 2.1.0, o índice convencional das versões anteriores, que multiplicava as cirurgias por dia de funcionamento por uma permanência hipotética, deu lugar às unidades fixas de castração equivalentes: o cenário anual de esforço (15% da população estimada de cães e gatos, no padrão) dividido pela capacidade anual de uma unidade fixa, de 24 cirurgias por dia em 264 dias de funcionamento (doze meses de 22 dias úteis), ou 6.336 cirurgias, modelo sugerido pelo guia de manejo ético do Ministério Público de Minas Gerais (Minas Gerais, 2019). A base grava a mediana dos sorteios, com três casas decimais (`unid_castracao_equiv_med`); a interface permite alterar a capacidade diária e os dias de funcionamento. O resultado é carga cirúrgica nominal: não dimensiona estruturas nem vagas, porque as cirurgias podem ser realizadas também em clínicas particulares, unidades de vigilância e unidades móveis, e não expressa capacidade de acolhimento, cujo dimensionamento depende de fluxos de admissão e de permanência.

## Bases

| Arquivo | Conteúdo |
|---|---|
| `base_mestre_corrigida.csv` | Formato longo: 853 municípios × 8 anos = 6.824 registros, com a origem de cada contagem canina |
| `base_consulta_v8.csv` | Base de consulta: 853 linhas × 22 variáveis, igual a `interface/base_consulta.csv`; mesmas variáveis da v7, com os registros estaduais dos três municípios de código com seis dígitos |
| `razao_apoio.json` | Regra da razão de apoio, razão mediana entre gatos e cães vacinados, coberturas padrão, razão resultante e municípios a que se aplica (nenhum na base v8) |
| `leitura_qc.json` | Controle da leitura das planilhas estaduais: municípios por ano, municípios do anexo federal sem registro estadual, códigos completados pelo dígito verificador e linhas iniciadas por número não reconhecidas |
| `divergencias.csv` | Divergências caninas entre as fontes e anulações por correção pontual, com a classe de cada uma (529 registros na base v8, nenhum anulado) |
| `dados_municipios_app_corrigido.csv` | Versão intermediária com os nomes antigos (21 variáveis) |
| `apB_numeros_v2.json`, `resultados_numeros.json`, `sensibilidade_mesmo_ano.json` | Números do Apêndice B e do Capítulo 6 na implementação em Python, para comparação |
| `razoes_fixas.json`, `figura2_confrontos.png` | Confronto das estimativas e das razões fixas com os levantamentos municipais, na implementação em Python; a Figura 2 da dissertação é a gerada pelo Stata |
| `c6.md`, `apB.md` | Textos gerados em Python do Capítulo 6 e do Apêndice B, para comparação |

As saídas das três últimas linhas integram apenas o pacote completo entregue ao Programa com a dissertação, e não este repositório.

## Códigos do IBGE

Em todas as planilhas estaduais, de 2018 a 2025, três municípios aparecem com o código de seis dígitos, sem o dígito verificador: Coronel Murta (311950), Estrela do Indaiá (312470) e Três Pontas (316940). Até a versão 2.1.1, a leitura exigia sete dígitos e descartava essas linhas, de modo que os três municípios ficavam sem população, sem porte e sem registro felino. Desde a versão 2.2.0, a leitura completa o dígito pelo algoritmo do IBGE (3119500, 3124708 e 3169406) e registra os códigos completados em `leitura_qc.json`.

A regra geral do dígito (pesos 1-2-1-2-1-2) reproduz 845 dos 850 códigos de sete dígitos informados nas planilhas. As cinco exceções são códigos oficiais com dígito atribuído fora da regra e foram mantidas como informadas:
- Cônego Marinho, 3117836;
- Guaraciama, 3128259;
- Ninheira, 3144658;
- Ponto Chique, 3152131;
- São Francisco, 3161103.

## Principais números da base v8

| Grandeza | Valor |
|---|---|
| Registros caninos alterados pela regra | 529 (528 em 2022 e 1 em 2018) |
| Agregação conjunta, cães | 3.861.493 (3.794.702 a 3.930.023) |
| Agregação conjunta, gatos | 872.170 (836.035 a 910.031) |
| Validação temporal das contagens de cães | Erro mediano de 7,3%; 84,6% das previsões dentro de ±20% |
| Validação temporal das contagens de gatos | Erro mediano de 13,6% em 5.117 previsões de 853 municípios; 64,1% dentro de ±20% (análise em Stata, sessão 11) |
| Unidades fixas de castração equivalentes (cenário de 15%) | Soma das medianas municipais: 112,1; municípios com uma unidade ou mais: 9 |
| Divergências caninas de 2022 | 503 deslocamentos, 7 diferenças inferiores a 10% e 18 sem mecanismo identificado |
| Municípios com alerta de registro | 21 |
| Porte de referência (853 municípios) | Canil 1: 735; Canil 2: 64; UVZ 1: 41; UVZ 2: 10; UVZ 3: 3 |
| Municípios com razão de apoio | Nenhum |
