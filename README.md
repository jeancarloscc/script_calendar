# Script Calendar 📅

![GitHub repo size](https://img.shields.io/github/repo-size/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub forks](https://img.shields.io/github/forks/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub open issues](https://img.shields.io/github/issues/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub open pull requests](https://img.shields.io/github/issues-pr/jeancarloscc/script_calendar?style=for-the-badge)

> Ferramenta de linha de comando que extrai eventos de cronogramas em PDF (ou CSV) e os envia para o Google Calendar, inserindo eventos novos e atualizando os que já existem.

## 🎯 Sobre o Projeto

O **Script Calendar** automatiza o processo tedioso de copiar eventos de cronogramas (editais, calendários acadêmicos) para o Google Calendar. Desenvolvido seguindo princípios de **Clean Code** e **Clean Architecture**, o projeto oferece:

- 📄 **Extração automática** de eventos de tabelas em PDF (pdfplumber) ou de arquivos CSV
- 🤖 **Detecção inteligente** de colunas (título e data) usando fuzzy matching
- 🔄 **Sincronização** com o Google Calendar: insere eventos novos e atualiza os existentes (mesmo título)
- 🕒 **Horários**: reconhece `08:30`, `08h30`, `15h` e intervalos como `08:30-10:00`
- 🎨 **Profiles JSON** para formatos de PDF que a detecção automática não acerta

> 💡 **Inspiração:** Este projeto foi baseado e inspirado no [pdf-calendar-scraper](https://github.com/caiofrota/pdf-calendar-scraper) de [Caio Frota](https://github.com/caiofrota), expandindo suas funcionalidades com arquitetura limpa, detecção automática de colunas e atualização de eventos existentes.

### Como funciona

```mermaid
flowchart LR
    A["Cronograma (PDF ou CSV)"] --> B["Linhas da tabela (pdfplumber)"]
    B --> C["Mapeamento de colunas (profile ou auto-detecção)"]
    C --> D["Eventos (Event)"]
    A -- CSV --> D
    D --> E["Google Calendar (insere ou atualiza)"]
```

Detalhes de módulos, fluxo e decisões técnicas em [ARCHITECTURE.md](ARCHITECTURE.md).

### Ajustes e melhorias

O projeto está em constante evolução e as próximas atualizações serão voltadas para:

- [x] Extração de eventos de PDF com pdfplumber
- [x] Auto-detecção de colunas (fuzzy matching)
- [x] Sincronização com Google Calendar (insert/update)
- [x] Profiles JSON para diferentes formatos
- [x] Entrada em CSV e coluna de data final separada nos profiles
- [x] Testes automatizados
- [ ] Suporte para PDFs escaneados (OCR)
- [ ] Interface web (Flask/FastAPI)
- [ ] CI/CD com GitHub Actions
- [ ] Suporte para múltiplos calendários

## 💻 Pré-requisitos

- **Python 3.12+** (`requires-python = ">=3.12"` no `pyproject.toml`)
- **Poetry** para gerenciamento de dependências (ou pip)
- Para enviar ao Google Calendar:
  - projeto no **Google Cloud Console** com a Calendar API habilitada
  - **Service Account** com a chave JSON baixada

Sem credenciais, a CLI funciona em modo de pré-visualização (`--dry-run`).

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

O projeto não lê variáveis de ambiente: credenciais, ID do calendário e fuso horário são passados por argumento.

## ☕ Usando Script Calendar

### CLI (`python -m script_calendar` ou `script-calendar`)

```bash
# Pré-visualizar eventos com auto-detecção de colunas (não contata o Google)
poetry run python -m script_calendar cronogramas/cronograma.pdf --dry-run

# Usar um profile quando a auto-detecção escolhe as colunas erradas
poetry run python -m script_calendar cronogramas/cronograma.pdf \
  --profile configs/profiles/ufopa.json \
  --dry-run

# Salvar a pré-visualização em JSON
poetry run python -m script_calendar cronogramas/cronograma.pdf --dry-run --output preview.json

# Mapear colunas interativamente e salvar um novo profile
poetry run python -m script_calendar cronogramas/cronograma.pdf \
  --interactive-map \
  --save-profile configs/profiles/novo_profile.json

# Testar credenciais e acesso ao calendário (nenhum evento é enviado)
poetry run python -m script_calendar cronogramas/cronograma.pdf \
  --credentials secrets/credencial.json \
  --calendar-id "primary" \
  --test-connection

# Enviar de fato (insere ou atualiza)
poetry run python -m script_calendar cronogramas/cronograma.pdf \
  --credentials secrets/credencial.json \
  --calendar-id "primary" \
  --timezone America/Belem \
  --confirm
```

| Argumento | Descrição |
|---|---|
| `pdf` | Arquivo PDF ou CSV de entrada |
| `--dry-run` | Só mostra os eventos extraídos |
| `--profile` | Profile JSON com o formato da tabela |
| `--interactive-map` / `--save-profile` | Escolhe as colunas manualmente e salva o profile |
| `--output` | Grava a pré-visualização em JSON |
| `--credentials` / `--calendar-id` | Chave do service account e calendário de destino |
| `--timezone` | Fuso IANA para eventos com horário (padrão `UTC`) |
| `--test-connection` | Só valida o acesso ao calendário |
| `--confirm` | Necessário para enviar os eventos |

Sem `--confirm`, mesmo com credenciais, nada é enviado.

### Script `run_app.py`

Atalho com valores padrão para o fluxo recorrente do autor (o mesmo do notebook original): sempre envia ao Google Calendar e não tem modo dry-run. Padrões: entrada `cronogramas/cronograma_ufopa.csv`, credenciais `secrets/credencial.json`, fuso `America/Belem`.

```bash
poetry run python run_app.py --pdf cronogramas/cronograma.pdf --calendar-id "primary"
```

<!-- VALIDAR: DEFAULT_CAL_ID em run_app.py é o ID de um calendário pessoal; confirmar se deve ficar no repositório -->

### Entrada em CSV

Um CSV com as colunas `title`, `start` e `end` dispensa o parsing de PDF. Datas em ISO: `YYYY-MM-DD` (dia inteiro) ou `YYYY-MM-DDTHH:MM` (com horário). `end` é opcional.

```csv
title,start,end
Publicação do Edital,2025-11-10,
Prova objetiva,2025-12-07T08:00,2025-12-07T12:00
```

### Profiles

Profiles ficam em `configs/profiles/` (`ufopa.json`, `docas.json`). Chaves aceitas:

| Chave | Descrição |
|---|---|
| `mappings.title`, `mappings.date` | Índice das colunas de título e data |
| `mappings.date_end` | Índice de uma coluna separada de data final |
| `date_parsing.interval_patterns` | Regex com grupos `start` e `end` para intervalos |
| `date_parsing.single_date_pattern` | Regex de data única (padrão `\d{1,2}/\d{1,2}/\d{4}`) |
| `options.skip_rows_keywords` | Ignora linhas cuja primeira célula contém essas palavras |
| `options.fallback_month_from_end` | Completa `10 a 12/11/2025` com mês/ano da data final |
| `options.pdf_text_x_tolerance` | Tolerância do pdfplumber entre palavras (use `1` se as palavras saírem grudadas) |

### Exemplo de saída (`run_app.py`)

```
📖 Extraindo eventos do PDF...
   Encontradas 46 linhas na tabela
   Auto-detectado: {'title': 0, 'date': 1}
   ✅ 45 eventos extraídos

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

# Com pytest (não está nas dependências do projeto; instale antes)
poetry run pip install pytest pytest-cov
poetry run pytest -v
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
│   ├── services/          # Parser de PDF e leitor de CSV
│   └── cli/               # CLI (python -m script_calendar)
├── tests/                 # Testes unitários
├── configs/profiles/      # Profiles JSON por formato de PDF
├── cronogramas/           # PDFs/CSVs de entrada (ignorado pelo git)
├── secrets/               # credencial.json da service account (ignorado pelo git)
├── notebooks/             # Notebook original (script_calender.ipynb)
├── tools/                 # Scripts auxiliares (preview, debug, exemplos, runner de testes)
├── run_app.py             # Script com padrões fixos do fluxo do autor
└── pyproject.toml         # Dependências e metadados
```

Ferramentas em `tools/`:

- `preview_dataframe.py` — mostra os eventos extraídos como DataFrame (`--profile`, `--csv` para exportar)
- `debug_pdf.py` — diagnóstico passo a passo do parsing de um PDF
- `example_update_event.py` — exemplo de atualização de evento pelo ID do Google
- `run_tests_simple.py` — executa os testes sem pytest

## 📚 Documentação Adicional

- [ARCHITECTURE.md](ARCHITECTURE.md) — módulos, fluxo de dados e decisões técnicas
- [CONTRIBUTING.md](CONTRIBUTING.md) — ambiente, commits, PRs e testes

## 🛠️ Tecnologias Utilizadas

- **Python 3.12+**
- **Poetry** — gerenciamento de dependências
- **pdfplumber** — extração de tabelas de PDF
- **google-api-python-client** / **google-auth** — integração com o Google Calendar
- **pandas** — pré-visualização em `tools/preview_dataframe.py`
- **difflib** — fuzzy matching na detecção de colunas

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
