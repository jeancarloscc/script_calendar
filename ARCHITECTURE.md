# Arquitetura

Como o Script Calendar está organizado e por quê, para quem vai mexer no código. Instalação e uso estão no [README](README.md).

## Visão geral

O projeto lê um cronograma (tabela em PDF ou CSV), converte cada linha em um `Event` e envia os eventos ao Google Calendar, atualizando os que já existem com o mesmo título. O código segue um layout de Clean Architecture em `src/script_calendar/`: as dependências apontam para dentro (adapters/services → ports → core).

## Módulos principais

| Módulo | Responsabilidade | Arquivos-chave |
|---|---|---|
| `core/entities` | Entidade de domínio `Event` (dataclass imutável: `id`, `title`, `start`, `end` opcional) | `event.py` |
| `core/usecases` | `EventService`: adicionar, listar, buscar e atualizar eventos via porta | `event_service.py` |
| `ports` | Protocolo `EventRepository` (`add`, `list`, `find_by_title`, `update`) | `repository.py` |
| `adapters` | Implementações concretas: Google Calendar e repositório em memória | `google_calendar.py`, `inmemory_repository.py` |
| `services` | Parsing de PDF (tabelas, datas, horários, auto-detecção) e leitura de CSV | `pdf_parser.py`, `csv_reader.py` |
| `cli` | CLI completa (`python -m script_calendar`) | `cli/__main__.py` |
| raiz | Script com padrões fixos do fluxo do autor | `run_app.py` |

## Fluxo de dados

```mermaid
flowchart LR
    A["Arquivo de entrada"] -->|".pdf"| B["extract_table_rows_from_pdf"]
    A -->|".csv"| F["extract_events_from_csv"]
    B --> C{"Profile?"}
    C -->|"--profile / --interactive-map"| D["extract_events(rows, profile)"]
    C -->|"não"| E["auto_map_from_rows"]
    E --> D
    D --> G["list[Event]"]
    F --> G
    G --> H["Pré-visualização / --output JSON"]
    G -->|"--confirm"| I["GoogleCalendarAdapter"]
    I --> J{"find_by_summary"}
    J -->|"encontrado"| K["update"]
    J -->|"não encontrado"| L["add"]
```

1. **Leitura da tabela** — `extract_table_rows_from_pdf` (`services/pdf_parser.py`) usa `page.extract_table()` do pdfplumber em todas as páginas. A opção `pdf_text_x_tolerance` do profile ajusta a separação de palavras.
2. **Mapeamento de colunas** — por ordem: profile (`--profile`), mapeamento interativo (`--interactive-map`) ou `auto_map_from_rows`, que pontua cada coluna contra palavras-chave (`ATIVIDADES`, `DISCIPLINA`, `PERÍODO`, `DATA`...) com `difflib` e dá peso alto a colunas com datas `DD/MM/AAAA`. Sem mapeamento, assume título na coluna 0 e data na coluna 1.
3. **Conversão em eventos** — `extract_events` tenta, nesta ordem:
   1. coluna de data final separada (`mappings.date_end`);
   2. regex de intervalo do profile (`interval_patterns`, grupos `start`/`end`);
   3. delimitador `" a "` ou `" e "`, completando a data inicial com mês/ano da final (`fallback_month_from_end`);
   4. regex de data única.

   Depois extrai o horário (`08:30`, `08h30`, `15h`, intervalos) do texto da data. Evento no mesmo dia com hora de início e sem hora de fim dura 1 hora. Linhas sem data reconhecível são descartadas sem aviso.
4. **CSV** — `extract_events_from_csv` lê `title`, `start`, `end` em ISO, com a mesma regra de 1 hora.
5. **Envio** — para cada evento, `find_by_summary` procura pelo título; se acha, `update` no primeiro resultado; senão, `add`.

## Decisões técnicas

- **Título como identificador do evento.** `add` grava `iCalUID = title`, e `find_by_summary` busca primeiro por `iCalUID` e, como fallback, por busca textual (`q=`) filtrando título exato, para eventos criados antes dessa convenção. Consequência: dois eventos com o mesmo título no cronograma viram um só no calendário, e mudar o título cria um evento novo.
- **Dia inteiro × com horário.** Se `start` tem hora diferente de meia-noite, o adapter envia `dateTime` + `timeZone`; senão envia `date`, com a data final somada de um dia (a API do Google trata o fim de eventos de dia inteiro como exclusivo).
- **Imports tardios de `pdfplumber` e das bibliotecas do Google.** Ficam dentro das funções para que parsing e testes rodem sem essas dependências; a falta delas vira `RuntimeError` com mensagem clara.
- **Adapter do Google fora da porta.** `GoogleCalendarAdapter` não implementa `EventRepository` (`update` recebe o `event_id` do Google, e a busca é `find_by_summary`). A CLI e o `run_app.py` chamam o adapter diretamente, sem `EventService`.
- **Profiles em JSON.** Cada instituição publica cronogramas com layouts diferentes; em vez de codificar cada formato, um profile em `configs/profiles/` descreve colunas, regex e opções.
- **Envio exige `--confirm`.** Na CLI, mesmo com credenciais, nada é enviado sem a flag; `--test-connection` valida o acesso sem enviar.

## Dependências externas

- **Google Calendar API v3** — via service account (`google-auth`, `google-api-python-client`), escopo `https://www.googleapis.com/auth/calendar`. O calendário precisa estar compartilhado com o e-mail do service account.
- **pdfplumber** — extração de tabelas; não lê PDFs escaneados (sem camada de texto).
- **pandas** — usado só em `tools/preview_dataframe.py`.

## Limitações conhecidas

- Só a primeira tabela de cada página é lida (`page.extract_table()`).
- Datas só no formato `DD/MM/AAAA` por padrão; outros formatos exigem regex no profile.
- O mapeamento interativo salva só `title` e `date` (sem `date_end` nem regex).
- `run_app.py` não tem modo dry-run e exige o arquivo de credenciais.
- O entry point `script-calendar` declarado em `pyproject.toml` aponta para `script_calendar.cli:main`, que não existe (falta `cli/__init__.py`); use `python -m script_calendar`.
- `__version__` em `src/script_calendar/__init__.py` (`0.1.0`) diverge da versão do `pyproject.toml` (`0.2.0`).
