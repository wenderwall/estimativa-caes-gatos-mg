# Relatório de testes funcionais automatizados e conferência numérica

**Versão da ferramenta:** 2.2.1, com a base de consulta v8.
**Data:** 27 de novembro de 2026, das 14h19 às 14h20 (UTC), ou das 11h19 às 11h20 no horário de Brasília.
**Ambiente:** computador do autor, com Windows 10 (10.0.19045) e Python 3.14.10; Chromium 153.0.8010.12, o instalado pelo Playwright 1.63.0, sem `NAVEGADOR_EXECUTAVEL`, sem interface gráfica.
**Registro:** `testes/resultado_testes.json`, com o comando executado, o executável do navegador e a soma SHA-256 do `interface/index.html` testado (94356312…). Em relação à versão 2.2.0, mudaram só o rodapé da interface, que passa a apresentar as licenças como adotadas pelos titulares, e a versão fictícia do teste de atualização simulada. A bateria da versão 2.2.0, de 26 de novembro de 2026, também aprovou os 59 testes, mas rodou no ambiente de execução do assistente de IA usado no desenvolvimento (Linux, Python 3.13.18), com o Chromium 158.0.8127.36 daquele ambiente, e não com o instalado pelo Playwright.
**Rotinas:** `testes/teste_completo.py`, `testes/capturas.py`, `testes/convergencia.py` e `testes/calibracao.py`. A convergência e a calibração foram reexecutadas na versão 2.2.0, em 26 de novembro de 2026, no ambiente do assistente de IA, logo depois da bateria; o motor e a base não mudaram na versão 2.2.1.

Os testes abaixo são funcionais e de consistência da implementação. Não constituem validação epidemiológica das estimativas, avaliação de usabilidade com os usuários pretendidos, auditoria de segurança ou homologação institucional.

## Resultado geral

Foram aprovados 59 dos 59 testes.

| Grupo | O que se verifica |
|---|---|
| Carga | Base embutida lida (853 municípios). Modelo sem base convida a carregar o arquivo. Carga por arquivo escolhido. Arquivo inválido gera mensagem de erro e preserva a base anterior. |
| Servidor HTTP | O modelo servido por HTTP lê `metadados.json` e `base_consulta.csv` da mesma pasta. O arquivo pronto, servido na mesma pasta, usa a base e os metadados embutidos e não consulta esses arquivos. |
| Testes de aceitação | Lagoa Santa (cães e gatos), Belo Horizonte (cães e porte UVZ 3) e Abadia dos Dourados (cães e porte Canil 1). Nenhum município depende da razão de apoio, e nenhum fica sem população. Porte recalculado coincidente nos 853 municípios. |
| Metadados | Ressalvas, nota das coberturas, rodapé, versões e situação das licenças, derivados dos metadados. Com metadados alterados (versões fictícias posteriores às reais, anos, inclusive no aviso do período, e um confronto positivo), os textos da interface mudam sem edição do HTML. |
| Seleção | Busca sem acentos, seleção por teclado e busca pelo código do IBGE. Nomes iguais aos das planilhas estaduais, salvo as cinco diferenças de grafia entre fontes, exigidas por inteiro (Brazópolis, Estrela do Indaiá, Itatiaiuçu, Olhos-d'Água e São João del Rei). Três Pontas com a população (55.255) e o porte (Canil 2) da planilha estadual e com os gatos estimados pelo registro municipal. |
| Valores exibidos | Nos 853 municípios, os números exibidos coincidem com os do motor, as medianas de cães e de gatos ficam a até 1,5% das da base e as das unidades fixas equivalentes, gravadas com três casas decimais, a até 1,5% mais 0,0005 unidade. Os maiores afastamentos foram de 1,03% nos cães e de 0,95% no cenário de 15%, ambos em São Tomás de Aquino, e de 0,97% nos gatos (Taquaraçu de Minas). Nas unidades fixas, oito municípios de carga muito pequena ficaram a mais de 1,5% do valor gravado, apenas pelo arredondamento a três casas (o maior, Marilac: 0,0125 calculado e 0,013 gravado, −3,5%), todos dentro do critério programado. |
| Alertas e sinais | Nos 853 municípios, o quadro de alerta de registro aparece nos 21 municípios com alerta nos metadados, e só neles, com o texto previsto. O sinal de extremo inferior instável aparece onde o intervalo de 95% (simulação) é mais largo que a mediana, e só nas populações: 7 municípios para cães e 35 para gatos, na simulação do navegador. O aviso do período de referência aparece na tela. |
| Premissas | A cobertura canina de 0,67 multiplica a estimativa por 1,2762 (esperado: 1,2761) e não altera os gatos dos municípios com registro felino próprio. A cobertura felina abaixo de 0,40 tem efeito. Aviso de premissas alteradas, registro na minuta e restauração dos padrões. Capacidade diária de 12 cirurgias dobra as unidades fixas equivalentes, e 220 dias de funcionamento as multiplicam por 2,4, como esperado, com registro na minuta. Rótulos e nota das unidades fixas equivalentes. Num registro fictício sem registro felino (Três Pontas assim marcado e depois restaurado), a razão de apoio é de 0,223 gato por cão; a cobertura felina de 0,37 multiplica os gatos por 0,673/0,37, e a canina de 0,67 praticamente não os altera. |
| Cruzamento com o Stata | Medianas felinas de Coronel Murta, Estrela do Indaiá, Três Pontas e Poços de Caldas nos cenários 1 (coberturas de referência), 3 (cobertura canina de 0,67) e 5 (cobertura felina de 0,37, com piso de 0,10) da sessão 11 da análise em Stata, versão 6 das rotinas (`resultados/sensibilidade_municipios.csv`), e cirurgias anuais de Três Pontas nos cenários 1 e 5, a até 1,5% dos valores do Stata; maior afastamento, de +0,33%, em Estrela do Indaiá, no cenário 5. |
| Linguagem | Termos vedados ausentes, salvo as negações previstas. Selo felino condicionado à cobertura adotada, sem a qualificação de estimativa conservadora; nome "intervalo de 95% (simulação)" e aviso de que a versão revisada não dispensa revisão e assinatura. |
| Minuta | Campos digitados refletidos, marcador da fundamentação e dez seções. Razão de apoio aplicada exibida na tela e no método da minuta, com as coberturas (registro fictício, com cobertura felina de 0,37: 0,406 gato por cão), e descarte do registro fictício, com Três Pontas de volta ao registro municipal. As nove referências conferidas por inteiro. Versão da ferramenta registrada, sem afirmação de licença. Unidades fixas equivalentes descritas como carga nominal, com capacidade e calendário. Período de referência registrado, sem projeção para o ano corrente. Extremo inferior instável marcado e explicado (gatos de Lagoa Santa). Alertas de registro nas ressalvas, com a referência da fonte municipal acrescentada à lista (Belo Horizonte e Patos de Minas) e as letras de ano das duas planilhas de Belo Horizonte de 2026 só quando ambas são citadas; alerta de divergência sem mecanismo com a variação da média (Carlos Chagas, 2018). Escape de HTML nos campos livres. Brasão mantido só na memória. |
| Impressão | Marca "MINUTA" e "Página X de Y" em todas as páginas. Versão revisada sem a marca. Só a minuta é impressa. Fecho e assinatura na mesma página. |
| Celular e segurança | Em 390 px de largura, sem rolagem horizontal. Sem erros de console e sem requisições a endereços externos. |
| Conferência completa | Nenhuma falha nas oito grandezas dos 853 municípios (tabela adiante). |

## Implementação do motor e erro de simulação

**Convergência.** Reexecutada na versão 2.2.0, com a base v8. Com 2 milhões de sorteios, os motores em JavaScript e em Python (numpy e scipy) diferem até 0,10% em 34 das 36 grandezas comparadas. Foram seis municípios, cada um com mediana e percentis de 2,5 e 97,5 de cães e de gatos. As exceções são o percentil 2,5 dos cães de Itaú de Minas, com 0,20%, e o dos gatos de Lagoa Santa, com 0,36%, compatíveis com o erro de simulação a esse número de sorteios. A implementação, portanto, coincide; as diferenças restantes são de simulação.

**Execuções de 10 mil sorteios.** O afastamento de cada execução em relação ao valor quase convergido depende do município e do percentil: é pequeno nas medianas e maior nos percentis extremos, sobretudo no percentil 2,5 dos gatos de municípios com série felina muito variável, como mostra a tabela de calibração adiante. Não há, por isso, limite único válido para todos os municípios. Em Lagoa Santa, a base e o navegador, execuções independentes, diferem cerca de 4% nesse percentil (452 e 471).

**O caso de Lagoa Santa.** Para o percentil 2,5 dos gatos:
- 120 réplicas de 10 mil sorteios em Python tiveram média de 455, desvio-padrão de 10,3 (2,3%) e faixa central de 95% de 436 a 475; os dados de Lagoa Santa não mudaram na base v8;
- o valor gravado na base de consulta, 452, cabe nessa faixa;
- o valor do navegador, 471, também cabe;
- na análise oficial da dissertação, executada no Stata (versão 6 das rotinas), o valor correspondente é 442, publicado na Tabela 5; sua precisão é examinada à parte na dissertação, contra o percentil teórico do modelo, de 454,8.

**Calibração em todos os municípios.** Aqui, calibração designa a comparação do erro de simulação entre implementações, e não a calibração epidemiológica da cobertura. A tabela compara a base gravada e o navegador com valores quase convergidos (400 mil sorteios). Os sete municípios cujo percentil felino de 2,5 está abaixo de 5% da mediana foram excluídos da linha correspondente. Reexecutada na versão 2.2.0, a calibração deu os resumos abaixo. As mudanças em relação à versão 2.1.1 decorrem dos três municípios que passaram a ter registro felino próprio e do deslocamento, a partir de Coronel Murta, das sequências de sorteios da base e dos valores quase convergidos, que percorrem os municípios na ordem do código.

| Grandeza | Base: viés médio | Base: desvio-padrão | Base: maior desvio | Navegador: viés médio | Navegador: desvio-padrão | Navegador: maior desvio |
|---|---|---|---|---|---|---|
| Cães, mediana | 0,00% | 0,08% | 0,82% | 0,08% | 0,06% | 0,34% |
| Cães, percentil 2,5 | 0,01% | 0,53% | 3,46% | 0,20% | 0,24% | 2,69% |
| Cães, percentil 97,5 | −0,01% | 0,25% | 1,45% | −0,57% | 0,36% | 2,14% |
| Gatos, mediana | 0,00% | 0,15% | 0,94% | 0,00% | 0,03% | 0,23% |
| Gatos, percentil 2,5 | 0,12% | 0,97% | 14,8% | 1,15% | 2,55% | 64,8% |
| Gatos, percentil 97,5 | 0,01% | 0,41% | 1,74% | −0,09% | 0,12% | 0,56% |

No navegador, o "viés médio" não é viés do método. Como a semente é fixa, todos os municípios reutilizam a mesma amostra padronizada, e o erro dessa única amostra se repete.

**Municípios com série felina muito variável.** Em sete deles (Caeté, Guarda-Mor, Jampruca, Lontra, Marliéria, Nova União e Pingo-d'Água), o percentil 2,5 felino aproxima-se do piso de um animal vacinado. As diferenças relativas ficam grandes, mas envolvem poucos animais.

**Truncamento da cobertura.** A base pré-computada trunca a cobertura sorteada entre 0,40 e 1,00. A interface usa 0,10 a 1,00, para que os cenários exploratórios abaixo de 0,40 tenham efeito. Com as premissas padrão, os dois truncamentos são equivalentes, porque nenhum sorteio se aproxima de 0,40. Nos cenários extremos, os resultados não são idênticos aos que o motor original daria.

## Critério da conferência

Uma diferença dentro da tolerância nominal (1,5% nas medianas e 3% nos extremos, mais o arredondamento da base) é aprovada; nas unidades fixas equivalentes, gravadas com três casas decimais, o arredondamento considerado é de 0,0005. Fora dela, é aceita como erro de simulação quando não excede três erros-padrão da diferença entre duas execuções independentes. Na conferência completa, que reúne 6.824 comparações, o limite sobe para 4,5 erros-padrão (correção de Bonferroni).

O erro-padrão de cada percentil vem da densidade da razão entre vacinados e cobertura:
- t de Student para a média de vacinados;
- quadratura de Gauss–Hermite de cinco pontos para a cobertura.

| Grandeza (853 municípios) | Dentro da tolerância | Só dentro do erro de simulação | Fora de ambos |
|---|---|---|---|
| Cães, mediana | 853 | 0 | 0 |
| Cães, percentil 2,5 | 847 | 6 | 0 |
| Cães, percentil 97,5 | 852 | 1 | 0 |
| Gatos, mediana | 853 | 0 | 0 |
| Gatos, percentil 2,5 | 812 | 41 | 0 |
| Gatos, percentil 97,5 | 853 | 0 | 0 |
| Cenário de 15%, mediana | 853 | 0 | 0 |
| Unidades fixas equivalentes, mediana | 853 | 0 | 0 |

## Reprodução

**No ambiente de desenvolvimento.** Em 26 de novembro de 2026, no ambiente de execução do assistente de IA usado no desenvolvimento (Linux), `python atualizar.py --dissertacao`, executado numa cópia do projeto sem nenhum arquivo gerado (pasta `dados` vazia e interface sem `index.html`, `base_consulta.csv` e `metadados.json`), com a pilha de `requirements.txt` (Python 3.13.18), refez a partir das fontes primárias as bases, o controle da leitura, a classificação das divergências, a razão de apoio, os metadados, a interface e as saídas auxiliares em Python do Capítulo 6 e do Apêndice B. Todos saíram idênticos byte a byte aos entregues, e a interface regenerada tem a mesma soma SHA-256 da testada. Essas saídas auxiliares não reproduzem a análise oficial da dissertação, executada no Stata e documentada no pacote analise_stata; as grandezas simuladas diferem entre as duas implementações pelo erro de simulação. Na versão 2.2.1, `python atualizar.py`, no mesmo ambiente, refez as bases idênticas byte a byte às da versão 2.2.0.

**Base original.** `rotina_python/motor_repro.py`, rotina do pacote completo, que reexecuta o motor original sobre a base reconstruída das fontes primárias, emulando a leitura anterior à versão 2.2.0, reproduziu a base de consulta original (v4) em todos os 853 municípios, nas medianas e nos limites dos intervalos.

**Por terceiros.** A identidade byte a byte só é garantida com as versões de `requirements.txt`.

## Limites

- **Navegadores:** a tabela abaixo resume a situação. A marca de rascunho e a numeração na página impressa usam caixas de margem (`@page`).

| Navegador | Situação |
|---|---|
| Chromium 153.0.8010.12 (Playwright 1.63.0), Windows 10 | Bateria completa da versão 2.2.1: 59 de 59, em 27 de novembro de 2026 |
| Chromium 158.0.8127.36, Linux, no ambiente do assistente de IA | Bateria completa da versão 2.2.0: 59 de 59, em 26 de novembro de 2026 |
| Chrome e Edge, versão 131 ou posterior | Mesmo motor do Chromium; caixas de margem disponíveis a partir da versão 131 |
| Firefox e Safari | Não testados. Sem caixas de margem, a minuta sairia sem a marca e sem a numeração |

- **Critérios:** alguns testes agregam várias verificações, e os de aceitação toleram o erro de simulação. São evidência de implementação, não prova formal.
- **Usabilidade e implantação:** não houve avaliação com usuários, teste na infraestrutura de instituições nem auditoria de segurança.
