# Como contribuir

**Problemas e sugestões.** Abra uma *issue* com:
- o município;
- as premissas usadas;
- o que se esperava e o que apareceu.

Se houver, anexe a captura de tela ou a minuta em PDF.

**Alterações.** Antes de propor um *pull request*:
1. Rode `python atualizar.py`.
2. Rode `python testes/teste_completo.py`. Todos os testes precisam passar.
3. Descreva a mudança em `CHANGELOG.md`.

**Linguagem.** A interface e a minuta não usam "validado", "recomendado", "necessário" (salvo na negação do cenário), "limite inferior", "intervalo de confiança" nem "vagas" (salvo na negação do indicador). O teste de vocabulário confere essa regra.

**Dados.** Alterações nas bases saem sempre das rotinas e de `parametros.json`, nunca de edição manual dos arquivos gerados.
