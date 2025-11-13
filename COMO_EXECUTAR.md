# Como Executar a Aplicação

## ✅ Aplicação principal: `run_app.py`

Este script replica a funcionalidade do notebook `script_calender.ipynb` de forma automatizada.

### 📋 O que o script faz:

1. **Extrai eventos** de um arquivo PDF (tabela com cronograma)
2. **Auto-detecta** as colunas (título e data) 
3. **Conecta** ao Google Calendar
4. **Insere ou atualiza** eventos:
   - Se o evento já existe → **atualiza**
   - Se é novo → **insere**

---

## 🚀 Como executar

### Passo 1: Preparar os arquivos

Você precisa de:

1. ✅ **PDF com cronograma** (ex: `cronograma_ufopa.pdf`)
2. ✅ **Credenciais do Google** (`credencial.json`)
3. ✅ **Calendar ID** do seu calendário

### Passo 2: Configurar o Calendar ID

O Calendar ID padrão no notebook está desatualizado. Você precisa:

#### Opção A: Usar seu calendário pessoal
```bash
poetry run python run_app.py --calendar-id "primary"
```

#### Opção B: Usar um calendário específico

1. Abra [Google Calendar](https://calendar.google.com)
2. Clique nos **3 pontos** ao lado do calendário desejado
3. Vá em **"Configurações e compartilhamento"**
4. Role até **"Integrar calendário"**
5. Copie o **"ID do calendário"** (ex: `abc123@group.calendar.google.com`)
6. Execute:

```bash
poetry run python run_app.py --calendar-id "SEU_CALENDAR_ID"
```

### Passo 3: Compartilhar o calendário com o service account

**Importante:** O service account precisa ter acesso de escrita ao calendário.

1. Abra seu arquivo `credencial.json`
2. Procure o campo `"client_email"` (algo como `nome@projeto.iam.gserviceaccount.com`)
3. Abra o Google Calendar
4. Vá em **Configurações do calendário**
5. Em **"Compartilhar com pessoas específicas"**, adicione o email do service account
6. Dê permissão: **"Fazer alterações em eventos"**

---

## 📝 Exemplos de uso

### Uso básico (usa defaults do notebook):
```bash
poetry run python run_app.py
```

### Especificar Calendar ID:
```bash
poetry run python run_app.py --calendar-id "primary"
```

### Usar outro PDF:
```bash
poetry run python run_app.py --pdf cronograma-FSCMPA.pdf --calendar-id "primary"
```

### Usar outro arquivo de credenciais:
```bash
poetry run python run_app.py \
  --pdf meu_cronograma.pdf \
  --credentials /caminho/para/creds.json \
  --calendar-id "abc123@group.calendar.google.com"
```

---

## 🔍 Saída esperada

Quando tudo funciona corretamente:

```
📄 PDF: cronograma_ufopa.pdf
🔑 Credenciais: credencial.json
📅 Calendar ID: primary
🌍 Timezone: America/Belem

📖 Extraindo eventos do PDF...
   Encontradas 46 linhas na tabela
   Auto-detectado: {'title': 0, 'date': 1}
   ✅ 45 eventos extraídos

📋 Preview dos eventos:
   1. Publicação do Edital de Abertura
      2025-11-10 → 2025-11-10
   2. Período de Impugnação ao Edital de Abertura
      2025-11-10 → 2025-11-12
   ...

🔗 Conectando ao Google Calendar...
   ✅ Conexão estabelecida

📤 Enviando eventos para o calendário...
   ➕ inserted: Publicação do Edital de Abertura (2025-11-10)
   ➕ inserted: Período de Impugnação ao Edital de Abertura (2025-11-10)
   ...

============================================================
✅ Concluído!
   45 eventos inseridos
   0 eventos atualizados
   0 eventos falharam
============================================================
```

---

## ❌ Problemas comuns

### Erro: "Not Found" (404)

```
❌ Erro ao conectar: Google Calendar access failed: <HttpError 404...
```

**Solução:** 
- O Calendar ID está incorreto OU
- O service account não tem acesso ao calendário
- Use `--calendar-id "primary"` para testar com seu calendário pessoal

### Erro: "Permission denied" (403)

**Solução:**
- Compartilhe o calendário com o email do service account (veja Passo 3 acima)

### Erro: "arquivo PDF não encontrado"

**Solução:**
- Coloque o PDF no mesmo diretório do script OU
- Use `--pdf /caminho/completo/para/arquivo.pdf`

### Avisos do PDF (não são erros fatais):

```
Cannot set gray stroke color because /'P12' is an invalid float value
```

**Isso é normal!** São avisos do parser PDF, mas os eventos são extraídos corretamente.

---

## 🔄 Executar novamente (atualização)

Se você rodar o script novamente com o mesmo PDF:
- **Eventos existentes** serão **atualizados** (não duplicados)
- **Novos eventos** serão **inseridos**

Isso replica o comportamento do notebook original.

---

## 🎯 Próximos passos

Depois que funcionar:

1. ✅ Adicione mais PDFs para processar
2. ✅ Ajuste o profile em `configs/profiles/ufopa.json` se necessário
3. ✅ Use `poetry run python -m script_calendar --help` para ver opções avançadas (CLI completo)

---

## 📚 Mais informações

- CLI completo com mais opções: `poetry run python -m script_calendar --help`
- Testes: `poetry run python tools/run_tests_simple.py`
- Documentação: veja `README.md` principal
