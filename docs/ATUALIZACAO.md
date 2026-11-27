# Roteiro de atualização anual

Siga este roteiro quando chegarem os dados de uma nova campanha de vacinação antirrábica. Em todos os passos, nenhum arquivo da interface precisa ser editado à mão.

## 1. Obter as fontes

Duas fontes precisam ser obtidas pelos canais de acesso à informação:
- **Planilha da SES-MG** com o resultado da campanha do novo ano, por município, pelo Serviço de Informação ao Cidadão.
- **Anexo do Ministério da Saúde** com os cães vacinados por município, abrangendo o novo ano, pelo Fala.BR.

Guarde o protocolo de cada pedido: ele vai para as referências.

## 2. Colocar as fontes na pasta

Copie os arquivos para `fontes_primarias/`. A planilha estadual deve conter o ano no nome, no padrão `*resvacob_<ano>*.xls`.

Depois, atualize as somas de verificação:

```
cd fontes_primarias
sha256sum *.xls *.xlsx *.csv > fontes_sha256.txt
```

## 3. Ajustar `parametros.json`

| Chave | O que mudar |
|---|---|
| `anos.ultimo` | Último ano de campanha disponível |
| `anos.referencia` | Anos que entram na média. É decisão metodológica: manter a série desde 2018 ou adotar janela móvel. Registre a escolha em `CHANGELOG.md`. |
| `anos.atipicos` | Anos excluídos da média por campanha atípica |
| `anos.populacao_atual` | Ano da planilha estadual da qual vem a população de referência |
| `anos.populacao_estimada_ate` | Último ano cujas planilhas trazem estimativas intercensitárias (crítica de valores deslocados) |
| `fontes.federal_arquivo`, `fontes.federal_aba` | Nome do novo anexo federal e da aba com os dados |
| `correcoes_pontuais` | Correções caso a caso, com o motivo, quando houver |
| `base` | Versão, data, rótulos e nome do arquivo da nova base de consulta (por exemplo, `v9`) |
| `ferramenta.versao` | Número intermediário aumentado (por exemplo, 2.3.0) |
| `ferramenta.licenca_situacao` | Situação das licenças exibida no rodapé. Altere-a apenas quando a titularidade e as autorizações institucionais estiverem confirmadas. |
| `levantamentos` | Novos levantamentos municipais de cães e gatos, se houver. Os textos dos confrontos são recalculados a partir dessa lista. |
| `textos` | Período no rodapé, citações, referências da minuta, ressalva sobre a correção da base e alertas de registro documentados a partir de fontes municipais (`textos.alertas_registro`), que devem ser revistos a cada nova base |
| `motor.capacidade_diaria`, `motor.dias_uteis` | Capacidade diária e dias de funcionamento por ano da unidade fixa de castração de referência (padrão: 24 e 264); só mudam se houver nova referência documentada |

As coberturas de referência (`motor.cobertura_caes` e `motor.cobertura_gatos`) só mudam se houver nova estimativa publicada. Nesse caso, atualize também `textos.cobertura_origem`, `textos.fontes_premissas` e a referência correspondente.

## 4. Rodar e examinar

```
python atualizar.py
```

O comando lê as fontes, refaz as bases e grava a nova base de consulta. Grava também os metadados, o bloco de metadados embutido no modelo (`interface/index_modelo.html`) e o `interface/index.html`.

Antes de publicar, examine o controle de qualidade que ele imprime. Ele informa, por ano, quantos registros caninos do anexo federal divergiram da planilha estadual e foram substituídos, e como as divergências se distribuem entre as classes de `dados/divergencias.csv`: deslocamento de linhas, diferença inferior a 10% e divergência sem mecanismo identificado, além dos registros anulados por correção pontual, quando houver (`docs/ROTINA.md`).

O controle informa também como foram lidas as planilhas estaduais (`dados/leitura_qc.json`): os códigos de seis dígitos completados pelo dígito verificador, os municípios do anexo federal sem registro estadual em algum ano e as linhas iniciadas por número que não foram lidas como município. Os dois últimos casos aparecem como ATENÇÃO e devem ser resolvidos antes de publicar: abra a planilha e confira o código do município. Foi por esse caminho que se descobriu, na versão 2.2.0, que as versões anteriores descartavam Coronel Murta, Estrela do Indaiá e Três Pontas, cujos códigos as planilhas trazem com seis dígitos.

Divergências em grande número indicam problema na fonte, como o deslocamento de linhas encontrado em 2022, com 528 divergências, 503 delas deslocamentos. Antes de aceitar a substituição, compare as séries dos municípios afetados e documente a causa. Cada divergência sem mecanismo identificado gera alerta de registro na interface e na minuta; confira esses casos com os órgãos gestores sempre que possível.

## 5. Testar

```
python testes/teste_completo.py
python testes/capturas.py
```

Os testes de aceitação comparam o motor da interface com a nova base. Todos devem passar. O resultado fica em `testes/resultado_testes.json`, com data, navegador e soma SHA-256 da interface testada; publique-o junto com a nova versão. O segundo comando refaz as capturas de tela e a minuta de exemplo de `docs/capturas/`.

## 6. Publicar

1. Abra `interface/index.html`, consulte alguns municípios e imprima uma minuta.
2. Registre a versão em `CHANGELOG.md`.
3. Faça o *commit* e marque a versão (por exemplo, `git tag v2.3.0`).
4. Se a interface estiver publicada em servidor da rede interna, substitua no servidor o `index.html` regenerado. Ele usa a base e os metadados embutidos e não lê os arquivos da pasta; trocar apenas `base_consulta.csv` não o altera. Só o `index_modelo.html`, servido por HTTP, lê `metadados.json` e `base_consulta.csv` da mesma pasta: se for essa a forma adotada, substitua esses dois arquivos.

## O que não faz parte da atualização anual

As rotinas `tabelas_apB.py`, `gera_apB_v2.py`, `resultados.py`, `gera_c6.py`, `sensibilidade_mesmo_ano.py`, `razoes_fixas.py`, `figura_confrontos.py`, `impacto.py`, `verif_auditoria_v4.py` e `motor_repro.py` refazem em Python, para comparação, números da dissertação, que usou a série de 2018 a 2025 e cuja análise oficial foi executada no Stata. Não são necessárias para atualizar a ferramenta e integram apenas o pacote completo entregue ao Programa com a dissertação, e não este repositório.

Se o Ministério da Saúde ou a SES-MG mudarem o leiaute dos arquivos, ajuste os nomes de coluna em `rotina_python/le_fontes.py`. As colunas das planilhas estaduais são localizadas por palavras-chave do cabeçalho, e o código do município é aceito com seis ou com sete dígitos.
