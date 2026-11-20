#!/usr/bin/env python3
"""Script de diagnóstico para debug do parsing do PDF."""

import sys
from pathlib import Path

# Configurações
PDF_FILE = "cronogramas/cronograma_crm.pdf"

if not Path(PDF_FILE).exists():
    print(f"❌ Arquivo '{PDF_FILE}' não encontrado!")
    print(f"📁 Diretório atual: {Path.cwd()}")
    print("\nArquivos PDF disponíveis:")
    for pdf in Path("cronogramas").glob("*.pdf"):
        print(f"   - {pdf.name}")
    sys.exit(1)

print(f"🔍 Analisando: {PDF_FILE}")
print("=" * 60)

# 1. Extrair linhas do PDF
from script_calendar.services.pdf_parser import extract_table_rows_from_pdf, auto_map_from_rows, extract_events

print("\n📖 PASSO 1: Extraindo linhas do PDF...")
rows = extract_table_rows_from_pdf(PDF_FILE)
print(f"   ✅ Total de linhas extraídas: {len(rows)}")

# 2. Mostrar primeiras linhas
print("\n📋 PASSO 2: Primeiras 10 linhas do PDF:")
print("-" * 60)
for i, row in enumerate(rows[:10], 1):
    print(f"Linha {i}: {row}")
print("-" * 60)

# 3. Auto-detectar colunas
print("\n🎯 PASSO 3: Tentando detectar colunas automaticamente...")
auto_map = auto_map_from_rows(rows)

if auto_map:
    print(f"   ✅ Colunas detectadas: {auto_map}")
    print(f"      - Coluna TÍTULO: {auto_map.get('title')}")
    print(f"      - Coluna DATA: {auto_map.get('date')}")
else:
    print("   ❌ NÃO conseguiu detectar colunas automaticamente!")
    print("\n   💡 Possíveis razões:")
    print("      1. O cabeçalho do PDF não tem palavras como 'ATIVIDADES' ou 'DATA'")
    print("      2. A tabela não foi extraída corretamente")
    print("      3. O PDF tem formato diferente")

# 4. Mostrar conteúdo de cada coluna (primeiras linhas)
if rows and len(rows) > 0:
    print("\n📊 PASSO 4: Conteúdo das colunas (primeiras 5 linhas):")
    num_cols = max(len(row) for row in rows[:10])
    print(f"   Número de colunas detectadas: {num_cols}")
    
    for col_idx in range(num_cols):
        print(f"\n   Coluna {col_idx}:")
        for i, row in enumerate(rows[:5], 1):
            if col_idx < len(row):
                content = row[col_idx] or "(vazio)"
                print(f"      Linha {i}: {content[:60]}")

# 5. Tentar extrair eventos
print("\n🎬 PASSO 5: Tentando extrair eventos...")

if auto_map:
    profile = {"mappings": auto_map, "date_parsing": {}, "options": {}}
    events = extract_events(rows, profile=profile)
else:
    print("   ⚠️  Sem mapeamento automático, tentando mapeamento padrão (col 0 = título, col 1 = data)...")
    events = extract_events(rows, profile=None)

print(f"   📊 Eventos extraídos: {len(events)}")

if events:
    print("\n✅ SUCESSO! Eventos encontrados:")
    for i, e in enumerate(events[:5], 1):
        print(f"\n   {i}. {e.title}")
        print(f"      📅 Início: {e.start}")
        print(f"      📅 Fim: {e.end}")
    
    if len(events) > 5:
        print(f"\n   ... e mais {len(events) - 5} eventos")
else:
    print("\n❌ PROBLEMA: Nenhum evento foi extraído!")
    print("\n🔧 DIAGNÓSTICO - Possíveis causas:")
    print("   1. As datas não estão no formato reconhecido (DD/MM/AAAA)")
    print("   2. As colunas não foram mapeadas corretamente")
    print("   3. As linhas estão sendo filtradas (palavras-chave no skip)")
    
    print("\n💡 SOLUÇÃO - Teste manual:")
    print("   Tente mapear manualmente as colunas:")
    print("   Edite este script e adicione:")
    print("   ```python")
    print("   profile = {")
    print("       'mappings': {'title': 0, 'date': 1},  # ajuste os números")
    print("       'date_parsing': {},")
    print("       'options': {}")
    print("   }")
    print("   events = extract_events(rows, profile=profile)")
    print("   ```")

print("\n" + "=" * 60)
print("✅ Diagnóstico completo!")
