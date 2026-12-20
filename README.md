# Script Calendar 📅

![GitHub repo size](https://img.shields.io/github/repo-size/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub forks](https://img.shields.io/github/forks/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub open issues](https://img.shields.io/github/issues/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub open pull requests](https://img.shields.io/github/issues-pr/jeancarloscc/script_calendar?style=for-the-badge)

> Ferramenta de linha de comando que usa IA (Gemini) para extrair eventos de cronogramas em PDF para um CSV e envia o CSV para o Google Calendar, inserindo eventos novos e atualizando os que já existem.

## 🎯 Sobre o Projeto

O **Script Calendar** automatiza o processo tedioso de copiar eventos de cronogramas (editais, calendários acadêmicos) para o Google Calendar. Desenvolvido seguindo princípios de **Clean Code** e **Clean Architecture**, o projeto oferece:

- ✨ **Extração com IA** (`--ai`): o Gemini lê o PDF e gera um CSV para você revisar antes de enviar
- 📝 **Revisão antes do envio**: o envio é sempre feito a partir do CSV, que você pode corrigir à mão
- 🔄 **Sincronização** com o Google Calendar: insere eventos novos e atualiza os existentes (mesmo título)
- 🕒 **Horários e descrição**: eventos de dia inteiro ou com horário, com descrição opcional

> 💡 **Inspiração:** Este projeto foi baseado e inspirado no [pdf-calendar-scraper](https://github.com/caiofrota/pdf-calendar-scraper) de [Caio Frota](https://github.com/caiofrota), expandindo suas funcionalidades com arquitetura limpa, extração com IA e atualização de eventos existentes.

### Como funciona

```mermaid
flowchart LR
    A["Cronograma (PDF)"] -- "agenda arquivo.pdf --ai" --> B["CSV (title, start, end, description)"]
    B -- "revisão manual" --> B
    B -- "agenda arquivo.csv --confirm" --> C["Google Calendar (insere ou atualiza)"]
```

Detalhes de módulos, fluxo e decisões técnicas em [ARCHITECTURE.md](ARCHITECTURE.md).

### Ajustes e melhorias

O projeto está em constante evolução e as próximas atualizações serão voltadas para:

- [x] Extração de eventos de PDF com IA (Gemini) para CSV
- [x] Sincronização com Google Calendar (insert/update)
- [x] Entrada em CSV com descrição dos eventos
- [x] Testes automatizados
- [ ] Interface web (Flask/FastAPI)
- [ ] CI/CD com GitHub Actions
- [ ] Suporte para múltiplos calendários

## 💻 Pré-requisitos

- **Python 3.12+** (`requires-python = ">=3.12"` no `pyproject.toml`)
- **Poetry** para gerenciamento de dependências (ou pip)
- Para enviar ao Google Calendar:
  - projeto no **Google Cloud Console** com a Calendar API habilitada
  - **Service Account** com a chave JSON baixada
- Chave da API do Gemini (Google AI Studio), para ler PDFs com `--ai`

Sem credenciais do Google, a CLI só gera e mostra os eventos, sem enviar.

## 🚀 Instalando Script Calendar

```bash
git clone https://github.com/jeancarloscc/script_calendar.git
cd script_calendar

# Com Poetry (recomendado)
poetry install

# OU com pip
pip install -e .
```

Os comandos são os mesmos em Linux, macOS e Windows.

### Configuração do Google Calendar

1. Acesse o [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um projeto ou selecione um existente
3. Habilite a **Google Calendar API**
4. Crie um **Service Account**
5. Baixe as credenciais JSON e salve em `secrets/credencial.json` (pasta ignorada pelo Git)
6. Compartilhe seu calendário com o e-mail do service account (permissão de edição)
7. Copie o **ID do calendário** (Configurações do calendário → Integrar agenda)

> ⚠️ **IMPORTANTE**: Nunca comite o arquivo de credenciais no repositório. O `.gitignore` já ignora `secrets/`, `cronogramas/`, `credencial.json` e arquivos `*.json` soltos na raiz.

### Arquivo `.env`

A CLI lê um `.env` na pasta onde é executada (ignorado pelo Git). Os valores viram o padrão dos argumentos; um argumento passado na linha de comando sempre vence.

```
GEMINI_API_KEY=sua-chave          # obrigatória só para --ai
GOOGLE_CREDENTIALS=secrets/credencial.json
GOOGLE_CALENDAR_ID=primary
TIMEZONE=America/Belem
```

O modelo, o nível de raciocínio e o prompt do `--ai` ficam em `configs/llm.yaml` e `prompt/cronograma.md`.

## ☕ Usando Script Calendar

### CLI (`python -m script_calendar` ou `agenda`)

O fluxo tem três passos. Com o `.env` preenchido, não é preciso passar credenciais, calendário nem fuso.

```bash
# 1. Gerar o CSV com IA (cria cronogramas/cronograma.csv; nunca envia nada)
poetry run agenda cronogramas/cronograma.pdf --ai

# 2. Revisar o CSV à mão e conferir o que será enviado (não contata o Google)
poetry run agenda cronogramas/cronograma.csv --dry-run

# 3. Enviar (insere ou atualiza)
poetry run agenda cronogramas/cronograma.csv --confirm
```

Outros usos:

```bash
# Testar credenciais e acesso ao calendário (não precisa de arquivo; nenhum evento é enviado)
poetry run agenda --test-connection

# Salvar a pré-visualização em JSON
poetry run agenda cronogramas/cronograma.csv --dry-run --output preview.json

# Passar credenciais, calendário e fuso na linha de comando (vencem o .env)
poetry run agenda cronogramas/cronograma.csv \
  --credentials secrets/credencial.json \
  --calendar-id "primary" \
  --timezone America/Belem \
  --confirm

# Ver todas as opções
poetry run agenda --help
```

O envio é feito só a partir de CSV: rodar `agenda arquivo.pdf` sem `--ai` mostra o comando para gerar o CSV. O `--ai` não sobrescreve um CSV que já existe: renomeie ou apague o arquivo antes de rodar de novo.

| Argumento | Descrição |
|---|---|
| `pdf` | PDF (com `--ai`) ou CSV de entrada |
| `--dry-run` | Só mostra os eventos do CSV |
| `--output` | Grava a pré-visualização em JSON |
| `--credentials` / `--calendar-id` | Chave do service account e calendário de destino (padrão: `GOOGLE_CREDENTIALS` / `GOOGLE_CALENDAR_ID`) |
| `--timezone` | Fuso IANA para eventos com horário (padrão: `TIMEZONE` ou `UTC`) |
| `--test-connection` | Só valida o acesso ao calendário |
| `--ai` | Gera um CSV a partir do PDF com o Gemini, para revisão |
| `--confirm` | Necessário para enviar os eventos |

Sem `--confirm`, mesmo com credenciais, nada é enviado.

### Script `run_app.py`

Atalho para o fluxo recorrente do autor: lê um CSV e sempre envia ao Google Calendar, sem modo dry-run (confira antes com `agenda arquivo.csv --dry-run`). Padrões: entrada `cronogramas/concurso_ufopa.csv`; credenciais e calendário de `GOOGLE_CREDENTIALS` e `GOOGLE_CALENDAR_ID` no `.env`; fuso de `TIMEZONE` ou `America/Belem`.

```bash
poetry run python run_app.py --pdf cronogramas/cronograma.csv
```

Apesar do nome, `--pdf` recebe um CSV; um PDF é recusado com o comando `--ai` para gerar o CSV.

<!-- VALIDAR: DEFAULT_CAL_ID em run_app.py é o ID de um calendário pessoal; confirmar se deve ficar no repositório -->

### Entrada em CSV

O `--ai` gera este formato, mas você também pode escrever o CSV à mão. Colunas: `title`, `start`, `end` e `description`. Datas em ISO: `YYYY-MM-DD` (dia inteiro) ou `YYYY-MM-DDTHH:MM` (com horário). `end` e `description` são opcionais; a descrição vai para o evento no Google Calendar.

```csv
title,start,end,description
Publicação do Edital,2025-11-10,,
Prova objetiva,2025-12-07T08:00,2025-12-07T12:00,Levar documento com foto
```

### Exemplo de saída (`run_app.py`)

```
📖 Lendo eventos do CSV...
   ✅ 45 eventos lidos

📋 Preview dos eventos:
   1. Publicação do Edital de Abertura
      2025-11-10 → 2025-11-10
   2. Período de Impugnação ao Edital
      2025-11-10 → 2025-11-12

🔗 Conectando ao Google Calendar...
   ✅ Conexão estabelecida

📤 Enviando eventos para o calendário...
   ➕ inserted: Publicação do Edital de Abertura (2025-11-10)
   ✏️  updated: Período de Impugnação ao Edital (2025-11-10)

============================================================
✅ Concluído!
   23 eventos inseridos
   22 eventos atualizados
============================================================
```

## 🧪 Executando os Testes

```bash
# Runner simples, sem dependências extras
poetry run python tools/run_tests_simple.py

# Com pytest (instalado pelo poetry install como dependência de desenvolvimento)
poetry run pytest -v

# Cobertura (pytest-cov não está nas dependências; instale antes)
poetry run pip install pytest-cov
poetry run pytest --cov=src/script_calendar --cov-report=html
```

Mais detalhes em [CONTRIBUTING.md](CONTRIBUTING.md#testes).

## 📁 Estrutura do Projeto

```
script_calendar/
├── src/script_calendar/
│   ├── core/
│   │   ├── entities/      # Event (entidade de domínio)
│   │   └── usecases/      # EventService
│   ├── ports/             # EventRepository (Protocol)
│   ├── adapters/          # Google Calendar e repositório em memória
│   ├── services/          # Extração com IA (PDF -> CSV) e leitor de CSV
│   └── cli/               # CLI (python -m script_calendar ou agenda)
├── tests/                 # Testes unitários
├── configs/llm.yaml       # Modelo e prompt usados por --ai
├── prompt/                # Instruções enviadas ao Gemini (cronograma.md)
├── cronogramas/           # PDFs/CSVs de entrada (ignorado pelo git)
├── secrets/               # credencial.json da service account (ignorado pelo git)
├── tools/                 # Scripts auxiliares (exemplo de atualização, runner de testes)
├── run_app.py             # Script com padrões fixos do fluxo do autor
└── pyproject.toml         # Dependências e metadados
```

Ferramentas em `tools/`:

- `example_update_event.py` — exemplo de atualização de evento pelo ID do Google
- `run_tests_simple.py` — executa os testes sem pytest

## 📚 Documentação Adicional

- [ARCHITECTURE.md](ARCHITECTURE.md) — módulos, fluxo de dados e decisões técnicas
- [CONTRIBUTING.md](CONTRIBUTING.md) — ambiente, commits, PRs e testes

## 🛠️ Tecnologias Utilizadas

- **Python 3.12+**
- **Poetry** — gerenciamento de dependências
- **google-genai** — Gemini, para extrair os eventos do PDF
- **PyYAML** — leitura de `configs/llm.yaml`
- **google-api-python-client** / **google-auth** — integração com o Google Calendar

## 📫 Contribuindo para Script Calendar

Veja [CONTRIBUTING.md](CONTRIBUTING.md). Bugs e sugestões via [Issues](https://github.com/jeancarloscc/script_calendar/issues).

## 🙏 Agradecimentos

Este projeto foi inspirado e baseado no trabalho de:

- [**Caio Frota**](https://github.com/caiofrota) - Criador do [pdf-calendar-scraper](https://github.com/caiofrota/pdf-calendar-scraper)

## 🤝 Colaboradores

Agradecemos às seguintes pessoas que contribuíram para este projeto:

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/jeancarloscc" title="Jean Carlos">
        <img src="https://github.com/jeancarloscc.png" width="100px;" alt="Foto do Jean Carlos no GitHub"/><br>
        <sub>
          <b>Jean Carlos</b>
        </sub>
      </a>
    </td>
  </tr>
</table>

## 😄 Seja um dos contribuidores

Quer fazer parte desse projeto? Sinta-se à vontade para:

- ⭐ Dar uma estrela no repositório
- 🐛 Reportar bugs via [Issues](https://github.com/jeancarloscc/script_calendar/issues)
- 💡 Sugerir melhorias
- 🔀 Enviar Pull Requests

## 📝 Licença

Esse projeto está sob licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

<div align="center">
  <p>Desenvolvido com ❤️ por <a href="https://github.com/jeancarloscc">Jean Carlos</a></p>
</div>
