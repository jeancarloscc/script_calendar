# Contribuindo

Como preparar o ambiente, organizar commits e abrir PRs no Script Calendar. Instalação e uso estão no [README](README.md); a organização do código, em [ARCHITECTURE.md](ARCHITECTURE.md).

## Ambiente de desenvolvimento

```bash
poetry install
poetry run pip install pytest pytest-cov   # pytest não está nas dependências do projeto
```

PDFs e CSVs de teste vão em `cronogramas/` e a chave do service account em `secrets/`; as duas pastas são ignoradas pelo Git. Nunca comite credenciais.

## Fluxo com Git

- Branch principal: `main`.
- Recomendado: uma branch por mudança, com prefixo do tipo (`feat/csv-delimitador`, `fix/horario-sem-fim`).
- Atualize a branch com rebase em vez de merge:

  ```bash
  git fetch origin && git rebase origin/main
  git pull --rebase
  git push --force-with-lease   # depois de rebase; nunca --force em branch compartilhada
  ```

- Em conflito: resolva os arquivos, `git add` e `git rebase --continue`.

## Mensagens de commit

O histórico mais antigo usa mensagens livres em português ("README.md atualizado"); a partir de `build: atualização da versão para 0.2.0` o projeto adota [Conventional Commits](https://www.conventionalcommits.org/pt-br/):

```text
tipo(escopo): descrição
```

- **Idioma**: português, descrição curta sem ponto final.
- **Tipos**: `feat`, `fix`, `docs`, `test`, `refactor`, `build`, `chore`.
- **Escopos** sugeridos (módulos reais): `ai`, `csv`, `cli`, `google`, `event`, `run_app`.
- Mudança incompatível: `!` depois do tipo e rodapé `BREAKING CHANGE: ...`.
- Issues: `Closes #n` no rodapé.

Exemplos:

```text
build: atualização da versão para 0.2.0
feat(ai): adiciona thinking_level e define modelo gemini-3.8-flash
fix(csv): evento sem hora de fim passa a durar 1 hora
```

## Pull Requests

- Um PR por assunto; prefira PRs pequenos.
- Preencha o [template de PR](.github/PULL_REQUEST_TEMPLATE.md).
- Antes de abrir: testes passando e documentação atualizada (README/ARCHITECTURE) quando mudar comportamento, argumentos da CLI ou o formato do CSV.
- PDF que a IA lê errado: prefira ajustar `prompt/cronograma.md` a mudar o código.

## Padrões de código

- Código, nomes e comentários em inglês; mensagens ao usuário em português.
- Solução mais simples que funciona: sem classes, camadas ou opções criadas "para o futuro".
- Comentários só para explicar o porquê.
- Trate erros onde a falha é esperada (arquivo, rede, API, entrada do usuário); no resto, deixe o erro aparecer.
- Respeite a direção das dependências: `core` não importa `adapters`, `services` nem `cli`.

Não há linter nem formatador configurado no projeto.

## Testes

Ficam em `tests/` (`test_ai_extractor.py`, `test_cli_ai.py`, `test_run_app.py`, `test_event_service.py`).

```bash
poetry run pytest -v                                                  # tudo
poetry run pytest tests/test_cli_ai.py::test_pdf_without_ai_is_refused_and_never_sends -v   # um teste
poetry run pytest --cov=src/script_calendar --cov-report=html         # cobertura em htmlcov/
poetry run python tools/run_tests_simple.py                           # sem pytest
```

Os testes não chamam o Gemini nem o Google: substituem os dois por objetos falsos (veja `tests/test_ai_extractor.py` e `tests/test_cli_ai.py`).

## Reportando problemas

Use os templates de [bug](.github/ISSUE_TEMPLATE/bug_report.md) ou de [funcionalidade](.github/ISSUE_TEMPLATE/feature_request.md). Em bugs de extração, inclua as linhas erradas do CSV gerado pelo `--ai` e, se possível, o trecho correspondente do PDF (sem dados pessoais).
