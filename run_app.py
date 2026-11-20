#!/usr/bin/env python3
"""
Script para executar a aplicação seguindo a lógica do notebook script_calender.ipynb

Este script:
1. Lê um PDF de cronograma
2. Extrai os eventos
3. Envia para o Google Calendar (insert ou update)

Uso:
    python run_app.py
    python run_app.py --calendar-id SEU_CALENDAR_ID
    python run_app.py --pdf outro_arquivo.pdf --calendar-id SEU_CALENDAR_ID
    python run_app.py --pdf eventos.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Configurações padrão do notebook
DEFAULT_CAL_ID = "9bf4e3a774772f3424f20ead9158b325e38a224c3bf17a34f1ba632b8050d1e4@group.calendar.google.com"
DEFAULT_PDF_FILE = "cronogramas/cronograma_maranhao.csv"
DEFAULT_CREDENTIALS_FILE = "secrets/credencial.json"
DEFAULT_TIMEZONE = "America/Belem"


def main():
    """Executa a aplicação conforme o notebook."""

    # Parse argumentos
    parser = argparse.ArgumentParser(
        description="Importar eventos de PDF para Google Calendar"
    )
    parser.add_argument(
        "--pdf",
        default=DEFAULT_PDF_FILE,
        help=f"Arquivo PDF ou CSV (colunas: title,start,end) com cronograma (padrão: {DEFAULT_PDF_FILE})"
    )
    parser.add_argument(
        "--credentials",
        default=DEFAULT_CREDENTIALS_FILE,
        help=f"Arquivo JSON com credenciais (padrão: {DEFAULT_CREDENTIALS_FILE})"
    )
    parser.add_argument(
        "--calendar-id",
        default=DEFAULT_CAL_ID,
        help="ID do calendário no Google Calendar"
    )
    parser.add_argument(
        "--timezone",
        default=DEFAULT_TIMEZONE,
        help=f"Fuso horário (padrão: {DEFAULT_TIMEZONE})"
    )
    args = parser.parse_args()

    PDF_FILE = args.pdf
    CREDENTIALS_FILE = args.credentials
    CAL_ID = args.calendar_id
    TIMEZONE = args.timezone

    # Verificar se os arquivos existem
    if not Path(PDF_FILE).exists():
        print(f"❌ Erro: arquivo PDF '{PDF_FILE}' não encontrado")
        print(f"   Coloque o arquivo PDF no diretório: {Path.cwd()}")
        return 1

    if not Path(CREDENTIALS_FILE).exists():
        print(
            f"❌ Erro: arquivo de credenciais '{CREDENTIALS_FILE}' não encontrado")
        print(
            f"   Coloque o arquivo JSON de credenciais no diretório: {Path.cwd()}")
        return 1

    print(f"📄 PDF: {PDF_FILE}")
    print(f"🔑 Credenciais: {CREDENTIALS_FILE}")
    print(f"📅 Calendar ID: {CAL_ID}")
    print(f"🌍 Timezone: {TIMEZONE}")
    print()

    # Importar os módulos necessários
    try:
        from script_calendar.services.pdf_parser import extract_table_rows_from_pdf, extract_events, auto_map_from_rows
        from script_calendar.services.csv_reader import extract_events_from_csv
        from script_calendar.adapters.google_calendar import GoogleCalendarAdapter
    except ImportError as e:
        print(f"❌ Erro ao importar módulos: {e}")
        print("\nInstale as dependências:")
        print("  poetry install")
        print("ou")
        print("  pip install -e .")
        return 2

    # 1. Extrair eventos do PDF
    print("📖 Extraindo eventos do PDF...")
    try:
        if PDF_FILE.lower().endswith(".csv"):
            events = extract_events_from_csv(PDF_FILE)
        else:
            rows = extract_table_rows_from_pdf(PDF_FILE)
            print(f"   Encontradas {len(rows)} linhas na tabela")

            # Auto-detectar colunas
            auto_map = auto_map_from_rows(rows)
            if auto_map:
                profile = {"mappings": auto_map, "date_parsing": {}, "options": {}}
                print(f"   Auto-detectado: {auto_map}")
            else:
                profile = None

            events = extract_events(rows, profile=profile)
        print(f"   ✅ {len(events)} eventos extraídos")

    except Exception as e:
        print(f"❌ Erro ao extrair eventos: {e}")
        return 3

    if not events:
        print("⚠️  Nenhum evento encontrado no PDF")
        return 0

    # Mostrar preview dos eventos
    print("\n📋 Preview dos eventos:")
    for i, e in enumerate(events[:5], 1):
        print(f"   {i}. {e.title}")
        print(f"      {e.start.date()} → {e.end.date() if e.end else 'n/a'}")
    if len(events) > 5:
        print(f"   ... e mais {len(events) - 5} eventos")

    # 2. Conectar ao Google Calendar
    print(f"\n🔗 Conectando ao Google Calendar...")
    try:
        adapter = GoogleCalendarAdapter(
            calendar_id=CAL_ID,
            credentials_file=CREDENTIALS_FILE,
            timezone=TIMEZONE,
        )

        # Testar conexão
        adapter.test_connection()
        print("   ✅ Conexão estabelecida")

    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")
        print("\nVerifique:")
        print("  - O arquivo de credenciais está correto")
        print("  - O Calendar ID está correto")
        print("  - O service account tem acesso ao calendário")
        return 4

    # 3. Enviar eventos (insert ou update)
    print(f"\n📤 Enviando eventos para o calendário...")
    inserted = 0
    updated = 0
    failed = 0

    for e in events:
        try:
            # Verificar se já existe (por summary)
            found = adapter.find_by_summary(e.title)

            if found:
                # Update
                adapter.update(found[0]["id"], e)
                updated += 1
                status = "✏️  updated"
            else:
                # Insert
                adapter.add(e)
                inserted += 1
                status = "➕ inserted"

            print(f"   {status}: {e.title} ({e.start.date()})")

        except Exception as exc:
            failed += 1
            print(f"   ❌ failed: {e.title} - {exc}")

    # Resumo final
    print(f"\n{'='*60}")
    print(f"✅ Concluído!")
    print(f"   {inserted} eventos inseridos")
    print(f"   {updated} eventos atualizados")
    if failed:
        print(f"   {failed} eventos falharam")
    print(f"{'='*60}")

    return 0 if failed == 0 else 5


if __name__ == "__main__":
    sys.exit(main())
