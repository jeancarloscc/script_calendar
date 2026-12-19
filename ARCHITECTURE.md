# Arquitetura

Como o Script Calendar está organizado e por quê, para quem vai mexer no código. Instalação e uso estão no [README](README.md).

## Visão geral

O projeto usa o Gemini para transformar um cronograma em PDF num CSV, que o usuário revisa; depois lê o CSV, converte cada linha em um `Event` e envia os eventos ao Google Calendar, atualizando os que já existem com o mesmo título. O código segue um layout de Clean Architecture em `src/script_calendar/`: as dependências apontam para dentro (adapters/services → ports → core).

## Módulos principais

| Módulo | Responsabilidade | Arquivos-chave |
|---|---|---|
| `core/entities` | Entidade de domínio `Event` (dataclass imutável: `id`, `title`, `start`, `end` opcional, `description`) | `event.py` |
| `core/usecases` | `EventService`: adicionar, listar, buscar e atualizar eventos via porta | `event_service.py` |
| `ports` | Protocolo `EventRepository` (`add`, `list`, `find_by_title`, `update`) | `repository.py` |
| `adapters` | Implementações concretas: Google Calendar e repositório em memória | `google_calendar.py`, `inmemory_repository.py` |
| `services` | Extração de eventos do PDF com IA para CSV e leitura de CSV | `ai_extractor.py`, `csv_reader.py` |
| `cli` | CLI completa (`python -m script_calendar` ou `agenda`) | `cli/__main__.py` |
| raiz | Atalho que envia um CSV com os padrões do `.env` | `run_app.py` |

## Fluxo de dados

```mermaid
flowchart LR
    A["PDF"] -->|"--ai"| B["extract_rows_with_ai (Gemini)"]
    B --> C["split_valid_rows"]
    C --> D["write_event_csv → arquivo.csv"]
    D -->|"revisão manual"| E["extract_events_from_csv"]
    E --> F["list[Event]"]
    F --> G["Pré-visualização / --output JSON"]
    F -->|"--confirm"| H["GoogleCalendarAdapter"]
    H --> I{"find_by_summary"}
    I -->|"encontrado"| J["update"]
    I -->|"não encontrado"| K["add"]
```

1. **Extração com IA** — `extract_rows_with_ai` (`services/ai_extractor.py`) envia o PDF ao Gemini com o prompt de `prompt/cronograma.md` e pede JSON no formato `AiEvent` (`title`, `start`, `end`, `description`). Modelo, temperatura e `thinking_level` vêm de `configs/llm.yaml`; a chave, de `GEMINI_API_KEY`.
2. **Validação** — `split_valid_rows` descarta linhas sem título, com data fora do ISO, com fuso ou com fim antes do início; a CLI lista as descartadas.
3. **CSV** — `write_event_csv` grava `arquivo.csv` ao lado do PDF e nunca sobrescreve um CSV existente (pode conter a revisão do usuário).
4. **Leitura** — `extract_events_from_csv` lê `title`, `start`, `end` e `description` em ISO. Evento com hora de início e sem fim dura 1 hora.
5. **Envio** — para cada evento, `find_by_summary` procura pelo título; se acha, `update` no primeiro resultado; senão, `add`.

## Decisões técnicas

- **Título como identificador do evento.** `add` grava `iCalUID = title`, e `find_by_summary` busca primeiro por `iCalUID` e, como fallback, por busca textual (`q=`) filtrando título exato, para eventos criados antes dessa convenção. Consequência: dois eventos com o mesmo título no cronograma viram um só no calendário, e mudar o título cria um evento novo.
- **Dia inteiro × com horário.** Se `start` tem hora diferente de meia-noite, o adapter envia `dateTime` + `timeZone`; senão envia `date`, com a data final somada de um dia (a API do Google trata o fim de eventos de dia inteiro como exclusivo).
- **Imports tardios das bibliotecas do Google Calendar.** Ficam dentro das funções para que a leitura de CSV e os testes rodem sem essas dependências; a falta delas vira `RuntimeError` com mensagem clara.
- **Adapter do Google fora da porta.** `GoogleCalendarAdapter` não implementa `EventRepository` (`update` recebe o `event_id` do Google, e a busca é `find_by_summary`). A CLI e o `run_app.py` chamam o adapter diretamente, sem `EventService`.
- **PDF só pela IA, envio só pelo CSV.** Cada instituição publica cronogramas com layouts diferentes; em vez de um parser de tabelas com regras por formato, o Gemini lê o PDF. Como a IA pode errar, o resultado vira um CSV que o usuário revisa, e só o CSV é enviado: `agenda arquivo.pdf` sem `--ai` é recusado.
- **Envio exige `--confirm`.** Na CLI, mesmo com credenciais, nada é enviado sem a flag; `--test-connection` valida o acesso sem enviar.

## Dependências externas

- **Google Calendar API v3** — via service account (`google-auth`, `google-api-python-client`), escopo `https://www.googleapis.com/auth/calendar`. O calendário precisa estar compartilhado com o e-mail do service account.
- **Gemini** — via `google-genai`, com o PDF enviado inteiro; a chave vem de `GEMINI_API_KEY` (ambiente ou `.env`).
- **PyYAML** — leitura de `configs/llm.yaml`.

## Limitações conhecidas

- A extração depende da API do Gemini (rede, cota e cerca de 70 s por PDF) e pode errar: o CSV precisa de revisão.
- Etapas que a IA devolve com data inválida são descartadas do CSV (a CLI lista quais).
- `run_app.py` não tem modo dry-run e exige o arquivo de credenciais.
