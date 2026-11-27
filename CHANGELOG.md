# Histórico de versões

O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/), e a numeração, o [versionamento semântico](https://semver.org/lang/pt-BR/). Nas atualizações anuais da base, aumenta-se o número intermediário (2.1.0, 2.2.0…).

## [2.2.1] – 2026-11-27

Revisão sem mudança nas estimativas, na base de consulta v8 nem no motor de cálculo.

### Alterado
- **Licenças adotadas.** Os titulares, a Universidade Federal de Minas Gerais e o Ministério Público do Estado de Minas Gerais, adotaram as licenças antes propostas: MIT para o código e CC BY 4.0 para as bases derivadas e a documentação. O rodapé da interface passa a dizer "Licenças adotadas pelos titulares, UFMG e MPMG" (`parametros.json`, `ferramenta.licenca_situacao`), e `LICENSE`, `LICENCA_DADOS.md`, `CITATION.cff` e `README.md` deixam de apresentá-las como propostas. A linha de direitos autorais de `LICENSE` passa a nomear os titulares.
- **Publicação.** O código passa a ser publicado em https://github.com/wenderwall/estimativa-caes-gatos-mg, com a interface em https://wenderwall.github.io/estimativa-caes-gatos-mg/. O repositório público não inclui as rotinas e as saídas auxiliares da dissertação nem o relatório técnico em PDF, que permanecem no pacote completo.
- **Teste da atualização simulada** (`testes/teste_completo.py`, item 12): a versão fictícia dos metadados passa de 2.2.0 a 2.3.0, para continuar posterior à real.
- **Capturas** (`docs/capturas/`): refeitas por `testes/capturas.py`, porque a minuta registra a versão da ferramenta.
- **Requisitos dos testes:** `requirements-testes.txt` passa a incluir o pandas, que a bateria importa, e o README passa a indicar o `pdftotext` (Poppler) e o modo UTF-8 do Python no Windows.
- **Relatório técnico em PDF** (`docs/relatorio_tecnico_produto.pdf`, só no pacote completo): refeito a partir do Apêndice C da versão 26 da dissertação, com a versão 2.2.1, a bateria de 27 de novembro de 2026, as licenças adotadas e os endereços de publicação.

### Corrigido
- **Ambiente da bateria de 26 de novembro de 2026** (versão 2.2.0), no README, em `docs/RELATORIO_TESTES.md` e na entrada 2.2.0 deste histórico: ela rodou no ambiente de execução do assistente de IA usado no desenvolvimento (Linux, Python 3.13.18), com o Chromium 158.0.8127.36 daquele ambiente, e não com o Chromium instalado pelo Playwright 1.63.0, que é o 153.0.8010.12. A reprodução antes descrita como feita "pelo autor" também rodou naquele ambiente.

### Verificado
- Bateria completa no computador do autor, em 27 de novembro de 2026: 59 de 59 testes, no Windows 10 (10.0.19045), com Python 3.14.10, Playwright 1.63.0 e o Chromium 153.0.8010.12 instalado pelo Playwright. A interface testada é a desta versão (SHA-256 94356312…28c156).
- No ambiente do assistente de IA, `python atualizar.py` refez as bases idênticas byte a byte às da versão 2.2.0; mudaram apenas `interface/index.html`, `interface/index_modelo.html` e `interface/metadados.json`.

## [2.2.0] – 2026-11-26

Nova versão da ferramenta, com a base de consulta v8. Corrige a leitura das planilhas estaduais, que descartava os três municípios cujo código do IBGE elas trazem com seis dígitos, sem o dígito verificador: Coronel Murta (311950), Estrela do Indaiá (312470) e Três Pontas (316940), assim registrados em todas as planilhas de 2018 a 2025. As versões anteriores exigiam sete dígitos; a base estadual reunia, por isso, 850 municípios, e esses três ficavam sem população, sem porte de referência e sem registro felino próprio.

### Corrigido
- **Leitura das planilhas estaduais** (`rotina_python/le_fontes.py` e `rotina_python/tabelas_apB.py`): o código do município passa a ser aceito com seis ou com sete dígitos; com seis, o dígito verificador é completado pelo algoritmo do IBGE (3119500, 3124708 e 3169406). A base estadual passa a 853 municípios e 6.824 registros, e os totais estaduais de cães passam a coincidir com os federais em 2021, 2023, 2024 e 2025; os de gatos, com a consolidação federal em 2023, 2024 e 2025.
- **Três municípios com dados próprios.** Coronel Murta, Estrela do Indaiá e Três Pontas passam a ter população de 2022 (8.200, 2.772 e 55.255 habitantes), porte de referência (Canil 1, Canil 1 e Canil 2) e estimativa felina pelo próprio registro de gatos vacinados, em lugar da razão de apoio. Os portes passam a 735 municípios no Canil 1 e 64 no Canil 2. Na base, os gatos de Coronel Murta passam de 507 para 393; os de Estrela do Indaiá, de 310 para 311; e os de Três Pontas, de 2.662 para 2.093.
- **Estrela do Indaiá, 2022.** O registro federal de 2022 (2.250 cães), que reproduz o estadual de Estrela do Sul e era anulado por correção pontual por falta de fonte estadual, passa à regra geral e recebe o valor estadual (1.153); `parametros.json` deixa de ter correções pontuais, e a média canina do município volta a apoiar-se em seis anos. As divergências de 2022 passam a 528: 503 deslocamentos (461 nas duas ordens e 42 só na alfabética), 7 diferenças inferiores a 10% e 18 divergências sem mecanismo identificado. A regra substitui 529 registros, 528 de 2022 e um de 2018 (Carlos Chagas).

### Alterado
- **Razão de apoio** mantida apenas como recurso de reserva, para município que, em atualização futura, tenha menos de dois anos válidos de registro felino; na base v8, nenhum município a usa. Recalculada com os 853 municípios, a razão padrão passa de 0,22323 para 0,22309 gato por cão (mediana das razões entre gatos e cães vacinados: 0,1756). Os metadados (`imputacao.municipios`) ficam vazios, e a interface deixa de exibir o selo e a ressalva da razão de apoio, que voltariam a aparecer se algum município dela dependesse.
- **Demais municípios.** Os dados de entrada dos outros 850 municípios não mudam. Como os sorteios seguem uma única sequência, na ordem do código, os 213 municípios anteriores a Coronel Murta mantêm exatamente os valores da v7; nos seguintes, as medianas variam até 0,88% para cães e 0,97% para gatos, por erro de simulação.
- **Conferência da interface:** o item que verificava Três Pontas sem população dá lugar à verificação de que nenhum município depende da razão de apoio e de que os municípios sem população, se houver, ficam sem porte.
- **Bateria de testes:** 59 testes (eram 57). Os de Três Pontas passam a verificar a população (55.255) e o porte (Canil 2) da planilha estadual e os gatos pelo registro municipal; a razão de apoio passa a ser exercida num registro fictício, depois descartado (dois testes e a verificação do descarte); o cruzamento com a análise em Stata usa os valores da versão 6 das rotinas (sessão 11); e as diferenças de grafia conhecidas passam a cinco, com Estrela do Indaíá, grafia da planilha estadual. Execução de 26 de novembro de 2026: 59 de 59, no Chromium 158 do ambiente do assistente de IA (correção registrada na versão 2.2.1).
- **Convergência e calibração** reexecutadas com a base v8: com dois milhões de sorteios, os motores em JavaScript e em Python diferem até 0,10% em 34 das 36 grandezas, 0,20% no percentil 2,5 dos cães de Itaú de Minas e 0,36% no dos gatos de Lagoa Santa.
- **`rotina_python/motor_repro.py`:** para reproduzir a base original (v4), emula a leitura anterior, esvaziando os campos estaduais dos três municípios de seis dígitos; assim, reproduz a v4 em todos os 853 municípios.
- **Textos auxiliares** (`gera_apB_v2.py` e `gera_c6.py`): sem o número fixo de 850 municípios, sem a anulação de Estrela do Indaiá e com a leitura dos códigos de seis dígitos; `impacto.py` e `resultados.py` com comentários e mensagens atualizados.
- **Capturas:** a primeira página da minuta de Lagoa Santa (`docs/capturas/07_minuta_lagoa_santa_p1.png` e `minuta_exemplo_lagoa_santa.pdf`) passa a registrar a versão 2.2.0 e a base v8; as capturas da tela (05 e 06) foram refeitas e saíram idênticas às anteriores.
- **Relatório técnico em PDF** (`docs/relatorio_tecnico_produto.pdf`) refeito a partir do Apêndice C da versão 22 da dissertação e revisto em 27 de novembro de 2026, a partir do Apêndice C da versão 25: nota sob a Figura 3 informa que as citações exibidas pela interface seguem a lista de referências da minuta, na qual Belo Horizonte (2026b) é a planilha municipal de campanhas de vacinação; frases das seções 4, 5, 8 e 9 foram reescritas, e as funções da versão 2.2.0 passaram a ser descritas sem o histórico das versões anteriores, que permanece neste arquivo. A ferramenta, a base, os testes e as capturas não mudaram.
- **Documentação:** `README.md`, `docs/ROTINA.md`, `docs/ATUALIZACAO.md` e `docs/RELATORIO_TESTES.md`.

### Adicionado
- **`dados/leitura_qc.json`**, gravado por `le_fontes.py`, com o número de municípios das planilhas estaduais por ano, os municípios do anexo federal sem registro estadual, os códigos completados pelo dígito verificador e as linhas iniciadas por número que não foram lidas como município. `atualizar.py` imprime alarme quando algum município fica sem registro estadual ou alguma linha não é reconhecida.

### Verificado
- Em 26 de novembro de 2026, `python atualizar.py --dissertacao`, executado numa cópia do pacote sem nenhum arquivo gerado (pasta `dados` vazia e interface sem `index.html`, `base_consulta.csv` e `metadados.json`), com a pilha de `requirements.txt` (Python 3.13.18), reproduziu byte a byte todos os arquivos gerados: bases, controle da leitura, classificação das divergências, razão de apoio, metadados, interface, figura de confronto e textos auxiliares. A interface regenerada é a mesma que a bateria testou.
- `motor_repro.py` reproduziu a base de consulta original (v4) em todos os 853 municípios, nas medianas e nos limites dos intervalos.
- A análise oficial da dissertação foi refeita no Stata sobre a base v8 (rotinas de análise, versão 6), em 26 de novembro de 2026; os arquivos de resultado em CSV e a figura de duas execuções iniciadas com o programa recém-aberto coincidiram byte a byte.

## [2.1.1] – 2026-11-25

Revisão da interface, com a mesma base de consulta v7. As estimativas gravadas na base não mudam. Com as premissas padrão, os valores exibidos são os da versão 2.1.0, salvo nos três municípios sem registro felino, em que a estimativa felina exibida aumenta cerca de 0,1%, porque a razão de apoio passa a ser aplicada com a precisão integral com que a base a calcula, e não arredondada a três casas.

### Alterado
- **Razão de apoio recalculada pelas coberturas adotadas.** Nos três municípios sem registro felino (Coronel Murta, Estrela do Indaiá e Três Pontas), a razão aplicada aos cães deixa de ser a coluna fixa `razao_apoio_gato` da base (0,223) e passa a ser a mediana das razões entre gatos e cães vacinados (0,1757) multiplicada pelo quociente entre as coberturas canina e felina do painel de premissas, a mesma regra da análise de sensibilidade em Stata da dissertação (Tabela 6). Nas coberturas padrão, a razão é a da base, agora em precisão integral (0,2232). Com a cobertura felina de 0,37, passa a 0,406, e os gatos de Três Pontas, de 2.663 para 4.843, como no Stata; com a cobertura canina de 0,67, os gatos praticamente não mudam, ao passo que, na versão 2.1.0, a razão fixa os elevava na mesma proporção dos cães, cerca de 27,6%. O erro-padrão de Monte Carlo usado na conferência acompanha a razão aplicada.
- **Selo da estimativa felina.** "ESTIMATIVA PROVAVELMENTE CONSERVADORA", fixo mesmo com premissas alteradas, dá lugar a "ESTIMATIVA CONDICIONADA À COBERTURA ADOTADA", acrescido, nos três municípios, de "OBTIDA PELA RAZÃO DE APOIO APLICADA AOS CÃES"; o rótulo da linha de gatos da minuta acompanha a mudança.
- **Razão exibida.** A ressalva, a origem dos gatos na tela e o método da minuta passam a exibir a razão efetivamente aplicada, e o método descreve a regra e as coberturas adotadas.
- **Bateria de testes:** o rótulo do teste dos valores exibidos passa a enunciar o critério programado (até 1,5% nas medianas de cães e de gatos; até 1,5% mais 0,0005 unidade nas unidades fixas equivalentes, gravadas com três casas decimais); o teste do selo verifica o novo texto e a ausência da qualificação de estimativa conservadora; e três testes novos verificam a resposta da razão de apoio às coberturas, o cruzamento com a análise em Stata (sessão 11, cenários 1, 3 e 5: medianas felinas dos três municípios e de Poços de Caldas e cirurgias de Três Pontas, a até 1,5%) e a exibição da razão aplicada na tela e na minuta. Execução de 25 de novembro de 2026: 57 de 57, no Chromium 153.
- **Convergência e calibração** (`testes/convergencia.py` e `testes/calibracao.py`): passam a usar a razão de apoio dos metadados, com precisão integral, e o navegador indicado em `NAVEGADOR_EXECUTAVEL`. Reexecutadas em 25 de novembro de 2026, deram os mesmos resumos da versão 2.1.0; só os valores quase convergidos dos três municípios com razão de apoio mudaram, cerca de 0,1%.
- **Capturas** da documentação e do Apêndice C da dissertação refeitas, com o novo selo, e **relatório técnico em PDF** (`docs/relatorio_tecnico_produto.pdf`) refeito a partir do Apêndice C da versão 20 da dissertação.
- **Documentação:** `README.md`, `docs/ROTINA.md` (nova seção "Razão de apoio") e `docs/RELATORIO_TESTES.md`, que passa a registrar os maiores afastamentos entre o navegador e a base.

### Adicionado
- **`dados/razao_apoio.json`**, gravado por `corrige_base.py`, com a regra, a razão mediana entre gatos e cães vacinados, as coberturas padrão, a razão resultante e os municípios a que se aplica; `atualizar.py` o incorpora aos metadados da interface (`imputacao`).

### Verificado
- Em 25 de novembro de 2026, `python atualizar.py --dissertacao`, executado numa cópia do pacote sem nenhum arquivo gerado (pasta `dados` vazia e interface sem `index.html`, `base_consulta.csv` e `metadados.json`), com a pilha de `requirements.txt` (Python 3.13.18), reproduziu byte a byte todos os arquivos gerados: bases, classificação das divergências, razão de apoio, metadados, interface, figura de confronto e textos auxiliares.

## [2.1.0] – 2026-11-24

Nova versão da ferramenta, com a base de consulta v7. As estimativas populacionais e o cenário de esforço são os mesmos da base v6; a base v7 difere dela apenas na coluna das unidades fixas, que substitui a do índice antigo.

### Alterado
- **Unidades fixas de castração equivalentes** no lugar do índice convencional do fluxo cirúrgico: o cenário anual de esforço dividido pela capacidade de uma unidade fixa, de 24 cirurgias por dia em 264 dias de funcionamento por ano (6.336 cirurgias anuais), modelo do guia de manejo ético do Ministério Público de Minas Gerais (Minas Gerais, 2019). A coluna `unid_castracao_equiv_med` substitui `ind_capacidade_cirurgica_med` na base, e o painel de premissas passa a oferecer a capacidade diária no lugar da permanência hipotética. A tela, a nota e os itens 4 e 6 da minuta descrevem o resultado como carga cirúrgica nominal, que não dimensiona estruturas, vagas nem acolhimento.
- **Rótulos:** "cenário de esterilizações" passa a "cenário de esforço de esterilização".
- **Confrontos:** a média dos censos animais de Belo Horizonte de 2018 e de 2021 a 2025 entra entre os levantamentos de `parametros.json`, e as ressalvas e a nota das coberturas passam a refletir os quatro confrontos; as duas planilhas da Prefeitura de Belo Horizonte de 2026 recebem letra de ano só na minuta que cita ambas.
- **Bateria de testes:** o navegador pode ser indicado na variável `NAVEGADOR_EXECUTAVEL`, registrada no resultado; a atualização simulada passa a usar versões fictícias posteriores às reais.
- **Relatório técnico em PDF** (`docs/relatorio_tecnico_produto.pdf`): refeito a partir do Apêndice C da versão 19 da dissertação, com a versão 2.1.0 e a base v7, as unidades fixas de castração equivalentes, a classificação das divergências, os alertas de registro, o aviso do período de referência, o sinal de extremo inferior instável, a bateria de 54 testes e as novas capturas. O confronto externo passa a incluir a média dos censos de Belo Horizonte dos anos de referência, com estimativas de 4,4% a 34,6% abaixo dos levantamentos para cães e de 39,1% a 52,3% para gatos. A lista de referências do relatório traz apenas as obras nele citadas.

### Adicionado
- **Classificação das divergências entre as fontes** (`rotina_python/classifica_divergencias.py` e `dados/divergencias.csv`): deslocamento de linhas na ordem do código do IBGE ou na alfabética, diferença inferior a 10%, anulação por correção pontual e divergência sem mecanismo identificado. Em 2022, 502 deslocamentos (460 nas duas ordens e 42 só na alfabética), 7 diferenças inferiores a 10% e 18 divergências sem mecanismo, além da anulação de Estrela do Indaiá; em 2018, a divergência de Carlos Chagas, sem mecanismo. O controle de qualidade de `atualizar.py` informa as classes por ano.
- **Alertas de registro** na tela e nas ressalvas da minuta, em 21 municípios: as 19 divergências sem mecanismo identificado, com os dois valores e a variação da média canina que o valor federal produziria, e os alertas documentados a partir de fontes municipais em `textos.alertas_registro`, os de Patos de Minas (registro felino de 2021) e de Belo Horizonte (série municipal de vacinados), cuja referência a minuta acrescenta à lista.
- **Aviso do período de referência** na tela e no item 5 da minuta: as estimativas representam a média das campanhas dos anos de referência e não constituem projeção para o ano corrente.
- **Sinal de extremo inferior instável** na tela e na tabela de resultados da minuta, com nota explicativa, quando o intervalo de 95% (simulação) é mais largo que a própria mediana.
- **Capturas da documentação** refeitas por `testes/capturas.py`, inclusive as do Apêndice C da dissertação.
- **Testes ampliados para 54:** unidades fixas e sua resposta à capacidade e aos dias de funcionamento, aviso do período, alertas em todos os municípios, sinal de instabilidade em todos os municípios e na minuta, letras de ano das referências de Belo Horizonte, alerta de divergência sem mecanismo e alertas de fontes municipais na minuta. Execução de 24 de novembro de 2026: 54 de 54, no Chromium 153.

### Verificado
- Em 24 de novembro de 2026, `python atualizar.py --dissertacao`, executado em cópia limpa do pacote com a pilha de `requirements.txt` (Python 3.13.18), reproduziu byte a byte todos os arquivos gerados: bases, classificação das divergências, interface, figura de confronto e textos auxiliares. A base v6 deixou de integrar o pacote, substituída pela v7.

## [2.0.1-r2] – 2026-11-17

Revisão da documentação e dos moldes das saídas auxiliares em Python. A interface, as bases, o motor de cálculo e os valores apresentados são os mesmos da versão 2.0.1.

### Alterado
- **Procedência das saídas de `--dissertacao`** (`README.md`, `docs/ROTINA.md`, ajuda e mensagens de `atualizar.py`): os números, os textos (`dados/c6.md` e `dados/apB.md`) e a figura de confronto gerados por `python atualizar.py --dissertacao` passam a ser identificados como saídas auxiliares da implementação em Python, para comparação; a análise oficial da dissertação foi executada no Stata e está documentada no pacote analise_stata.
- **Moldes `gera_c6.py` e `gera_apB_v2.py`:** aviso de procedência no início dos textos gerados; no Apêndice B, a pequena variação da soma das medianas passa a ser atribuída à compensação entre alterações positivas e negativas, e não à preservação do total pelo deslocamento. `dados/c6.md` e `dados/apB.md` foram regenerados.
- **Relatório de testes** (`docs/RELATORIO_TESTES.md`): no caso de Lagoa Santa, 439 passa a ser identificado como o valor da base de consulta, e 452 como o da análise oficial, publicado na Tabela 5 da dissertação; a reprodução por `--dissertacao` é qualificada como reprodução das saídas auxiliares. A data da bateria de testes, 9 de novembro de 2026, não muda.
- **Relatório técnico em PDF** (`docs/relatorio_tecnico_produto.pdf`): as faixas do confronto externo passam às da análise em Stata, de 4,4% a 28,3% para cães e de 39,1% a 52,3% para gatos.

### Verificado
- Em 17 de novembro de 2026, `python atualizar.py --dissertacao`, executado em cópia limpa com a pilha de `requirements.txt` (Python 3.13.18), reproduziu byte a byte todos os arquivos gerados do pacote: bases, interface, figura de confronto e textos regenerados. A bateria de 44 testes da interface não foi reexecutada, porque a interface não mudou.

## [2.0.1-r1] – 2026-11-17

Revisão da documentação. A interface, as bases, o motor de cálculo e os valores apresentados são os mesmos da versão 2.0.1.

### Alterado
- **Erro de simulação com 10 mil sorteios** (`docs/RELATORIO_TESTES.md` e relatório técnico em PDF): retirado o limite geral de cerca de 4% em relação ao valor convergido, que a tabela de calibração do próprio relatório não sustenta; o afastamento depende do município e do percentil e chega a 74,4% no percentil 2,5 dos gatos, mesmo excluídos os sete municípios próximos do piso de um animal.
- **Relatório técnico em PDF** (`docs/relatorio_tecnico_produto.pdf`): a reprodução integral passa a referir-se à base de consulta, idêntica byte a byte, e a análise da dissertação, executada em Stata, é identificada à parte, com as diferenças de simulação nas medianas.

## [2.0.1] – 2026-11-09

Revisão dos textos da interface e da minuta. As bases, o motor de cálculo e os valores apresentados são os mesmos da versão 2.0.0.

### Alterado
- **Indicador de capacidade** apresentado como índice convencional de planejamento: os controles passam a "Permanência hipotética (dias de funcionamento)" e "Dias de funcionamento no ano", e a nota e os itens 4 e 6 da minuta adotam a mesma definição. A conta não mudou.
- **Licenças** apresentadas como propostas também no rodapé (`ferramenta.licenca_situacao`), no item 3 da minuta, que deixa de afirmar código aberto, em `LICENCA_DADOS.md` e em `CITATION.cff`.
- **`atualizar.py`** grava os metadados também no bloco embutido do modelo, para que modelo, metadados e arquivo pronto não divirjam.
- **Documentação:** duas formas de publicação em rede interna (arquivo pronto e modelo), definição do indicador e versão da biblioteca gráfica de que depende a identidade binária da Figura 2.
- **Procedência da população nas razões fixas:** `razoes_fixas.json` passa a trazer o campo `origem_pop` (planilha da campanha de 2018, de ano de referência não indicado, ou referência censitária de 2022) no lugar de `ano_pop`; os valores não mudaram.

### Adicionado
- **Testes ampliados para 44:** rótulos e nota do indicador, descrição do indicador na minuta e ausência de consulta aos arquivos da pasta pelo arquivo pronto servido por HTTP. Os testes do rodapé e da versão na minuta passam a exigir a situação proposta das licenças.

### Removido
- Cópia de segurança `rotina_python/gera_c6_v9.py`, incluída por engano na revisão 2.0.0-r1.

## [2.0.0-r1] – 2026-11-07

Revisão do pacote. A interface (`interface/index.html`) e as bases são as mesmas da versão 2.0.0.

### Adicionado
- **Relatório técnico do produto** em PDF (`docs/relatorio_tecnico_produto.pdf`), para entrega em separado.
- **Registro dos testes** (`testes/resultado_testes.json`), com data, navegador, versões, comando e soma SHA-256 da interface testada. Nova execução: 41 de 41.
- **Figura 2 da dissertação** e confronto com as razões fixas (`razoes_fixas.py`, `figura_confrontos.py`), executados por `atualizar.py --dissertacao`.

### Alterado
- **Licenças** apresentadas como propostas, sujeitas à confirmação da titularidade.
- **Documentação:** matriz de navegadores, uso em rede interna, leitura do indicador de capacidade em dias úteis e texto do Capítulo 6 da v10 da dissertação (`dados/c6.md`).

## [2.0.0] – 2026-11-06

### Adicionado
- **Código aberto.** Código sob licença MIT; bases derivadas e documentação sob CC BY 4.0 (`LICENSE` e `LICENCA_DADOS.md`).
- **Parâmetros num só arquivo.** `parametros.json` reúne anos, coberturas, sorteios, semente, levantamentos de confronto, versão e textos.
- **Comando único de atualização.** `atualizar.py` refaz bases, metadados e interface, com controle das divergências entre as fontes.
- **Metadados embutidos.** Os textos da interface e da minuta que dependem do período e dos confrontos passam a vir dos metadados, sem edição do HTML.
- **Roteiro anual:** `docs/ATUALIZACAO.md`.
- **Reprodução e citação:** versões das bibliotecas (`requirements.txt`), citação (`CITATION.cff`) e textos gerados da dissertação (`dados/c6.md` e `dados/apB.md`) para comparação.
- **Testes ampliados para 41.** Os novos cobrem metadados, leitura por servidor HTTP, atualização dos textos, referências completas da minuta e fecho junto da assinatura.

### Alterado
- **Versão revisada.** A opção de retirar a marca passou a se chamar "Versão revisada para assinatura" e traz um aviso: a retirada da marca não dispensa revisão técnica, fundamentação e assinatura.
- **Impressão.** O fecho e a assinatura ficam juntos na mesma página.
- **Razão de apoio.** O teste agora cobre todos os municípios que usam a razão de apoio.
- **Nomes de arquivo.** Passaram a ser estáveis: `interface/base_consulta.csv` e `interface/metadados.json`.
- **Organização.** Código em `rotina_python`, dados gerados em `dados` e documentação em `docs`.

### Corrigido
- **Relatório de testes.** Com 2 milhões de sorteios, os motores em JavaScript e em Python diferem até 0,10% em 35 das 36 grandezas comparadas. A exceção é o percentil 2,5 dos gatos de Lagoa Santa, com 0,36%. O relatório anterior trazia afirmação mais forte que essa.

## [1.0.0] – 2026-11-06

### Adicionado
- Primeira versão: interface em arquivo único, rotina em Python, base de consulta v6 (853 municípios), testes funcionais (33) e minuta de parecer.
