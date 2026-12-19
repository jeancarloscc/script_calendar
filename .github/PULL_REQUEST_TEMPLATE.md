## Resumo
<!-- O que o PR faz, em 1–3 frases. -->

## Motivação
<!-- Por que é necessário; problema ou issue que resolve. -->

## Mudanças
<!-- Lista agrupada por tema, com o arquivo/módulo principal. -->
-

## Como testar
<!-- Comandos reais e o que observar. -->
1. `poetry run pytest -v`
2. `poetry run agenda cronogramas/<arquivo>.csv --dry-run`

## Checklist
- [ ] `poetry run pytest -v` (ou `tools/run_tests_simple.py`) passa
- [ ] Teste novo para mudança de comportamento
- [ ] README/ARCHITECTURE atualizados se mudou CLI, formato do CSV ou comportamento
- [ ] Nenhuma credencial ou cronograma pessoal incluído

## Issues relacionadas
<!-- Closes #n -->
