# Script Calendar 📅

![GitHub repo size](https://img.shields.io/github/repo-size/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub language count](https://img.shields.io/github/languages/count/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub forks](https://img.shields.io/github/forks/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub open issues](https://img.shields.io/github/issues/jeancarloscc/script_calendar?style=for-the-badge)
![GitHub open pull requests](https://img.shields.io/github/issues-pr/jeancarloscc/script_calendar?style=for-the-badge)

<div align="center">
  <img src="https://raw.githubusercontent.com/jeancarloscc/script_calendar/main/docs/screenshot.png" alt="Script Calendar Preview" width="600">
</div>

> Sistema automatizado para extração de eventos de PDFs e sincronização com Google Calendar. Converte cronogramas em formato PDF para eventos do calendário automaticamente, com suporte para detecção inteligente de colunas e atualização de eventos existentes.

## 🎯 Sobre o Projeto

O **Script Calendar** é uma ferramenta que automatiza o processo tedioso de adicionar eventos de cronogramas em PDF para o Google Calendar. Desenvolvido seguindo princípios de **Clean Code** e **Clean Architecture**, o projeto oferece:

- 📄 **Extração automática** de eventos de PDFs com tabelas
- 🤖 **Detecção inteligente** de colunas (título e data) usando fuzzy matching
- 🔄 **Sincronização bidirecional** - insere novos eventos e atualiza existentes
- 🎨 **Profiles customizáveis** para diferentes formatos de PDF
- 🧪 **Testado e documentado** - 100% dos testes passando

> 💡 **Inspiração:** Este projeto foi baseado e inspirado no [pdf-calendar-scraper](https://github.com/caiofrota/pdf-calendar-scraper) de [Caio Frota](https://github.com/caiofrota), expandindo suas funcionalidades com arquitetura limpa, detecção automática de colunas e sincronização bidirecional.

### Arquitetura

Estrutura organizada seguindo princípios de Clean Architecture:

```
src/script_calendar/
├── core/           # Entidades e casos de uso (business rules)
├── ports/          # Interfaces (ports)
├── adapters/       # Implementações concretas (adapters)
├── services/       # Serviços de aplicação (PDF parsing)
└── cli/            # Interface de linha de comando
```

### Ajustes e melhorias

O projeto está em constante evolução e as próximas atualizações serão voltadas para:

- [x] Extração de eventos de PDF com pdfplumber
- [x] Auto-detecção de colunas (fuzzy matching)
- [x] Sincronização com Google Calendar (insert/update)
- [x] Profiles JSON para diferentes formatos
- [x] Testes automatizados completos
- [ ] Suporte para PDFs escaneados (OCR)
- [ ] Interface web (Flask/FastAPI)
- [ ] CI/CD com GitHub Actions
- [ ] Suporte para múltiplos calendários

## 💻 Pré-requisitos

Antes de começar, verifique se você atendeu aos seguintes requisitos:

- **Python 3.9+** instalado
- **Poetry** para gerenciamento de dependências (recomendado) ou pip
- **Sistema operacional**: Linux, macOS ou Windows
- **Google Cloud Console** com Calendar API habilitada (para integração)
- **Service Account** do Google com credenciais JSON

## 🚀 Instalando Script Calendar

### Linux e macOS:

```bash
# Clone o repositório
git clone https://github.com/jeancarloscc/script_calendar.git
cd script_calendar

# Instale com Poetry (recomendado)
poetry install

# OU instale com pip
pip install -e .
```

### Windows:

```bash
# Clone o repositório
git clone https://github.com/jeancarloscc/script_calendar.git
cd script_calendar

# Instale com Poetry (recomendado)
poetry install

# OU instale com pip
pip install -e .
```

### Configuração do Google Calendar

1. Acesse [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um projeto ou selecione um existente
3. Habilite a **Google Calendar API**
4. Crie um **Service Account**
5. Baixe as credenciais JSON
6. Compartilhe seu calendário com o email do service account (permissão de edição)

> ⚠️ **IMPORTANTE**: Nunca comite o arquivo de credenciais no repositório! Use `.gitignore` e armazene em local seguro.

## ☕ Usando Script Calendar

### Uso Básico

```bash
# Modo dry-run (apenas visualiza eventos, não envia)
poetry run python run_app.py --pdf cronograma.pdf

# Enviar para Google Calendar (usando calendário primário)
poetry run python run_app.py \
  --pdf cronograma.pdf \
  --credentials /caminho/para/credenciais.json \
  --calendar-id "primary"
```

### Uso Avançado com CLI

```bash
# Dry-run com auto-detecção de colunas
poetry run python -m script_calendar cronograma.pdf --dry-run

# Usando profile customizado
poetry run python -m script_calendar cronograma.pdf \
  --profile configs/profiles/ufopa.json \
  --dry-run

# Mapeamento interativo de colunas
poetry run python -m script_calendar cronograma.pdf \
  --interactive-map \
  --save-profile configs/profiles/novo_profile.json

# Enviar com confirmação
poetry run python -m script_calendar cronograma.pdf \
  --credentials ~/.secrets/google_creds.json \
  --calendar-id "seu_calendar_id@group.calendar.google.com" \
  --confirm

# Testar conexão com Google Calendar
poetry run python -m script_calendar cronograma.pdf \
  --credentials ~/.secrets/google_creds.json \
  --calendar-id "primary" \
  --test-connection
```

### Exemplos de Saída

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
   0 eventos falharam
============================================================
```

## 🧪 Executando os Testes

```bash
# Com Poetry
poetry run python tools/run_tests_simple.py

# OU com pytest
poetry run pytest -v

# Com cobertura
poetry run pytest --cov=src/script_calendar --cov-report=html
```

## 📚 Documentação Adicional

- [COMO_EXECUTAR.md](COMO_EXECUTAR.md) - Guia completo de execução
- [RELATORIO_REFATORACAO.md](RELATORIO_REFATORACAO.md) - Análise técnica e melhorias aplicadas

## 🛠️ Tecnologias Utilizadas

- **Python 3.9+** - Linguagem principal
- **Poetry** - Gerenciamento de dependências
- **pdfplumber** - Extração de tabelas de PDF
- **google-api-python-client** - Integração com Google Calendar
- **google-auth** - Autenticação Google
- **difflib** - Fuzzy matching para detecção de colunas

## 📁 Estrutura do Projeto

```
script_calendar/
├── src/script_calendar/
│   ├── core/
│   │   ├── entities/      # Domain entities (Event)
│   │   └── usecases/      # Business logic (EventService)
│   ├── ports/             # Interfaces/Protocols
│   ├── adapters/          # Infrastructure (Google Calendar, In-Memory)
│   ├── services/          # Application services (PDF Parser)
│   └── cli/               # CLI interface
├── tests/                 # Unit tests
├── configs/               # Configuration profiles
├── run_app.py            # Main application script
├── pyproject.toml        # Dependencies and metadata
└── README.md             # This file
```

## 📫 Contribuindo para Script Calendar

Para contribuir com Script Calendar, siga estas etapas:

1. Faça um fork deste repositório
2. Crie um branch: `git checkout -b feature/nova-funcionalidade`
3. Faça suas alterações e adicione testes
4. Confirme suas alterações: `git commit -m 'feat: adiciona nova funcionalidade'`
5. Envie para o branch original: `git push origin feature/nova-funcionalidade`
6. Crie um Pull Request

**Convenções de Commit:**
- `feat:` - Nova funcionalidade
- `fix:` - Correção de bug
- `docs:` - Documentação
- `test:` - Testes
- `refactor:` - Refatoração
- `chore:` - Tarefas gerais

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
  <p>Seguindo princípios de <b>Clean Code</b> e <b>Clean Architecture</b></p>
</div>

