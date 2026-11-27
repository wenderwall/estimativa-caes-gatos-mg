# Estimativa populacional de cães e gatos com tutor – Minas Gerais

Ferramenta de código aberto que estima, para cada um dos 853 municípios de Minas Gerais, as populações de cães e gatos com tutor. Para cada município, ela apresenta:
- as estimativas, com a incerteza obtida por simulação de Monte Carlo;
- cenários de esforço de esterilização e a carga cirúrgica correspondente, expressa em unidades fixas de castração equivalentes;
- o porte de referência da unidade de vigilância de zoonoses;
- a comparação com as referências normativas em uso;
- alertas de registro nos municípios com divergência entre as fontes sem mecanismo identificado ou com indício documentado de erro de registro;
- uma minuta de parecer técnico para impressão.

É o produto técnico da dissertação "Ferramenta de gestão para estimativa populacional de cães e gatos e dimensionamento de infraestrutura de manejo em municípios de Minas Gerais", do Mestrado Profissional em Gestão de Serviços de Saúde da Escola de Enfermagem da UFMG (2026).

**Versão 2.2.1**, de 27 de novembro de 2026, com a base de consulta v8, de 26 de novembro de 2026. Em relação à versão 2.2.0, mudam a situação das licenças, agora adotadas pelos titulares, a Universidade Federal de Minas Gerais e o Ministério Público do Estado de Minas Gerais, e a documentação dos testes; as estimativas, a base e o motor de cálculo não mudaram. A versão 2.2.0 passou a aceitar o código de seis dígitos com que as planilhas estaduais identificam Coronel Murta, Estrela do Indaiá e Três Pontas, que ganharam população, porte de referência e estimativa felina pelo próprio registro de gatos vacinados, ficando a razão de apoio como recurso de reserva. A versão 2.1.1 havia passado a recalcular a razão de apoio com as coberturas adotadas no painel de premissas, e a versão 2.1.0 havia substituído o índice convencional do fluxo cirúrgico pelas unidades fixas de castração equivalentes, com capacidade diária e dias de funcionamento ajustáveis, e passado a exibir, na tela e na minuta, o período de referência das estimativas, o sinal de extremo inferior instável nos intervalos largos e os alertas de registro, com classificação automática das divergências entre as fontes. As mudanças estão em `CHANGELOG.md`.

## Situação

**O que existe e foi verificado:**
- interface implementada;
- 59 testes funcionais automatizados aprovados em 27 de novembro de 2026, na versão 2.2.1, no computador do autor (Windows 10, Python 3.14.10), com o Chromium 153 instalado pelo Playwright 1.63.0, e registro em `testes/resultado_testes.json` (data, navegador, versões e soma SHA-256 da interface testada);
- cadeia de cálculo reproduzida byte a byte a partir das fontes primárias.

**O que não houve:**
- avaliação de usabilidade com os usuários pretendidos;
- homologação por qualquer instituição.

Os testes atestam a implementação, e não a exatidão das estimativas. As estimativas são condicionais à hipótese de cobertura vacinal descrita adiante. A minuta é subsídio técnico: exige revisão, fundamentação e assinatura do responsável.

## Uso rápido

Abra `interface/index.html` no Chrome ou no Edge, ou use a interface publicada em <https://wenderwall.github.io/estimativa-caes-gatos-mg/>. A base já vem embutida no arquivo e nada é enviado para fora do navegador. Digite o nome ou o código do IBGE do município, ajuste as premissas se quiser e use "Gerar minuta para impressão".

A marca de minuta e a numeração das páginas impressas usam caixas de margem (`@page`), presentes no Chrome e no Edge a partir da versão 131. Em navegador sem esse recurso, a minuta sairia sem a marca e sem a numeração; por isso, imprima no Chrome ou no Edge.

Em computadores institucionais que bloqueiem a abertura de arquivos locais, a interface pode ser publicada em servidor da rede interna de duas formas. O arquivo pronto, `index.html`, usa a base e os metadados embutidos, mesmo quando servido por HTTP, e não consulta os arquivos da pasta: deve ser regenerado por `python atualizar.py` sempre que a base ou os metadados mudarem, e a simples troca de `base_consulta.csv` no servidor não o altera. O modelo sem base embutida, `index_modelo.html`, quando servido por HTTP, lê `metadados.json` e `base_consulta.csv` da mesma pasta. Em ambos os casos, o controle de acesso cabe à infraestrutura institucional, pois a interface não tem autenticação própria.

## Como funciona

A população com tutor é estimada pela divisão da média de animais vacinados nas campanhas antirrábicas dos anos de referência pela cobertura vacinal de referência. Essa cobertura é a proporção de domicílios do Sudeste com todos os animais vacinados, segundo a Pesquisa Nacional de Saúde de 2019. A incerteza da média e da cobertura é propagada por 10.000 sorteios.

Todos os municípios têm registro felino próprio. Se, em atualização futura, algum município tiver menos de dois anos válidos desse registro, a estimativa felina resultará da aplicação, em cada sorteio, de uma razão de apoio à estimativa canina: a mediana estadual das razões entre gatos e cães vacinados multiplicada pelo quociente entre as coberturas canina e felina adotadas, o que dá 0,223 gato por cão nas coberturas padrão. Nesse caso, a tela e a minuta exibirão a razão aplicada.

O cenário de esforço corresponde, no padrão, a 15% da população estimada de cães e gatos por ano. As unidades fixas de castração equivalentes dividem esse cenário pela capacidade de uma unidade fixa, de 24 cirurgias por dia em 264 dias de funcionamento por ano (6.336 cirurgias anuais), modelo sugerido pelo guia de manejo ético do Ministério Público de Minas Gerais (2019); os dois valores podem ser alterados no painel de premissas. O resultado é carga cirúrgica nominal: não dimensiona estruturas nem vagas, pois as cirurgias podem ser feitas também em clínicas particulares, unidades de vigilância e unidades móveis, e não expressa capacidade de acolhimento.

As estimativas representam a média das campanhas dos anos de referência, e não projeção para o ano corrente, aviso que a tela e a minuta exibem. Quando o intervalo de 95% (simulação) é mais largo que a própria mediana, a tela e a minuta marcam o extremo inferior como instável, porque o percentil de 2,5% varia muito entre simulações e não deve servir de limiar de decisão.

Antes do cálculo, os registros federais e estaduais são comparados registro a registro. Nos anos de referência, os valores divergentes do anexo federal são substituídos pelos das planilhas estaduais. A rotina classifica cada divergência (`dados/divergencias.csv`): deslocamento de linhas, quando o valor federal reproduz o estadual do município seguinte na ordem do código do IBGE ou na alfabética; diferença inferior a 10%; ou divergência sem mecanismo identificado. Registros anulados por correção pontual de `parametros.json`, quando houver, são listados à parte; na base v8, não há nenhum. Nestas últimas, a interface e a minuta exibem alerta de registro com a variação que o valor federal produziria; há também alertas documentados a partir de fontes municipais, como os de Patos de Minas e de Belo Horizonte. Os detalhes estão em `docs/ROTINA.md` e na dissertação.

**Limitações principais:**
- a cobertura domiciliar por qualquer via não equivale à cobertura individual das campanhas; a estimativa será conservadora se esta for inferior àquela, condição plausível, mas não demonstrada;
- os confrontos com levantamentos municipais existem só para Lagoa Santa e Belo Horizonte;
- os intervalos de 95% (simulação) não incluem o erro estrutural dessa hipótese.

## Estrutura

| Pasta ou arquivo | Conteúdo |
|---|---|
| `interface/` | `index.html` (pronto para uso), `index_modelo.html` (código da interface), `monta_index.py`, `base_consulta.csv`, `metadados.json` |
| `rotina_python/` | Leitura das fontes, montagem da base, crítica e correção das divergências e exportação da base de consulta |
| `dados/` | Bases geradas pela rotina, inclusive a classificação das divergências entre as fontes (`divergencias.csv`) |
| `fontes_primarias/` | Anexo do Ministério da Saúde e planilhas da SES-MG, com somas SHA-256 |
| `testes/` | Bateria de testes da interface, capturas da documentação, convergência e calibração do erro de simulação |
| `docs/` | Roteiro de atualização, descrição da rotina, relatório de testes e capturas de tela |
| `parametros.json` | Todos os parâmetros e textos que mudam de uma versão da base para outra |
| `atualizar.py` | Comando único que refaz bases, metadados e interface |

## Atualizar

```
pip install -r requirements.txt
python atualizar.py
```

O roteiro anual está em `docs/ATUALIZACAO.md`. Em resumo:
1. Coloque as novas planilhas em `fontes_primarias`.
2. Ajuste `parametros.json`.
3. Rode o comando acima e examine o controle de qualidade que ele imprime.
4. Rode os testes.

Os textos da interface que dependem do período e dos confrontos são atualizados a partir dos parâmetros, sem edição do HTML.

A opção `python atualizar.py --dissertacao` refaz as saídas auxiliares em Python do Capítulo 6 e do Apêndice B da dissertação (série de 2018 a 2025) e depende de rotinas que integram apenas o pacote completo entregue ao Programa com a dissertação, e não este repositório. Essas saídas servem à comparação: a análise oficial da dissertação foi executada no Stata e está documentada no pacote analise_stata que a acompanha, e as grandezas simuladas podem diferir entre as duas implementações pelo erro de simulação. A figura de confronto do produto é gerada com a versão do matplotlib fixada em `requirements.txt`; com outra versão, a imagem pode diferir em bytes, embora os dados que a originam (`dados/razoes_fixas.json`) permaneçam idênticos. A Figura 2 da dissertação é a gerada pelo Stata (sessão 9 do pacote analise_stata, com os oito confrontos).

## Testar

```
pip install -r requirements-testes.txt
python -m playwright install chromium
python testes/teste_completo.py
```

A bateria lê os PDFs da minuta com o `pdftotext`, do Poppler, que precisa estar no PATH; no Windows, pode-se usar a compilação oschwartz10612/poppler-windows. Também no Windows, defina `PYTHONUTF8=1` antes de rodar a bateria, para que a saída do `pdftotext` seja lida como UTF-8.

O resultado fica em `testes/resultado_testes.json`, e as capturas e os PDFs da minuta, em `testes/saida/`. Para usar um Chrome ou Chromium específico, indique o executável na variável `NAVEGADOR_EXECUTAVEL`; a bateria registrada, da versão 2.2.1, foi executada em 27 de novembro de 2026, no Windows 10, com o Chromium 153.0.8010.12 instalado pelo Playwright 1.63.0, sem essa variável. A bateria anterior, da versão 2.2.0, rodou em 26 de novembro de 2026 no ambiente de execução do assistente de IA usado no desenvolvimento (Linux, Python 3.13.18), com o Chromium 158.0.8127.36 daquele ambiente, e não com o instalado pelo Playwright. As capturas da documentação e do Apêndice C da dissertação (`docs/capturas/`) são refeitas por `python testes/capturas.py`.

## Licença e citação

**Situação:** as licenças abaixo foram adotadas pelos titulares, a Universidade Federal de Minas Gerais e o Ministério Público do Estado de Minas Gerais.

- **Código:** licença MIT (`LICENSE`).
- **Bases derivadas e documentação:** CC BY 4.0 (`LICENCA_DADOS.md`).
- **Fontes primárias:** são informações públicas obtidas por acesso à informação e não estão sob essas licenças.

Este repositório reúne a ferramenta, a rotina de atualização, os testes e a documentação. As rotinas e as saídas auxiliares da dissertação, o relatório técnico em PDF e o pacote de análise em Stata acompanham o pacote completo entregue ao Programa de Pós-Graduação em Gestão de Serviços de Saúde da UFMG.

Para citar, use `CITATION.cff`.

## Contribuir

Veja `CONTRIBUTING.md`.
