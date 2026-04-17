"""Exemplo de como atualizar eventos no Google Calendar quando as datas mudam."""

from datetime import datetime
from script_calendar.adapters.google_calendar import GoogleCalendarAdapter
from script_calendar.core.entities.event import Event
from script_calendar.core.usecases.event_service import EventService

# Configuração
calendar_id = "seu-calendario@group.calendar.google.com"
credentials_file = "caminho/para/credentials.json"

# Inicializar o adaptador
adapter = GoogleCalendarAdapter(
    calendar_id=calendar_id,
    credentials_file=credentials_file,
    timezone="America/Sao_Paulo"
)

# Criar o serviço
service = EventService(repository=adapter)

# ===== OPÇÃO 1: Atualizar evento se você já tem o event_id do Google =====
event_id = "abc123"  # ID retornado pelo Google Calendar
updated_event = Event(
    id="meu-evento-1",
    title="Aula de Python - NOVA DATA",
    start=datetime(2026, 2, 15, 14, 0),  # Nova data
    end=datetime(2026, 2, 15, 16, 0)
)
adapter.update(event_id, updated_event)
print(f"Evento {event_id} atualizado!")

# ===== OPÇÃO 2: Buscar evento pelo título e atualizar =====
titulo_evento = "Aula de Python"

# Buscar eventos pelo título
eventos_encontrados = adapter.find_by_summary(titulo_evento)

if eventos_encontrados:
    for evento_google in eventos_encontrados:
        # Verificar se não está deletado
        if evento_google.get("status") != "cancelled":
            event_id = evento_google["id"]
            
            # Criar evento atualizado com novas datas
            evento_atualizado = Event(
                id=titulo_evento,  # ou outro ID único
                title=titulo_evento,
                start=datetime(2026, 2, 20, 10, 0),  # NOVA DATA
                end=datetime(2026, 2, 20, 12, 0)
            )
            
            # Atualizar no Google Calendar
            adapter.update(event_id, evento_atualizado)
            print(f"✓ Evento '{titulo_evento}' atualizado para {evento_atualizado.start}")
else:
    print(f"✗ Evento '{titulo_evento}' não encontrado")

# ===== OPÇÃO 3: Atualizar múltiplos eventos em lote =====
eventos_para_atualizar = {
    "Aula de Matemática": datetime(2026, 3, 1, 14, 0),
    "Reunião de Projeto": datetime(2026, 3, 2, 9, 0),
    "Seminário": datetime(2026, 3, 3, 15, 0),
}

for titulo, nova_data in eventos_para_atualizar.items():
    eventos = adapter.find_by_summary(titulo)
    
    for evento_google in eventos:
        if evento_google.get("status") != "cancelled":
            event_id = evento_google["id"]
            
            evento_atualizado = Event(
                id=titulo,
                title=titulo,
                start=nova_data,
                end=datetime(nova_data.year, nova_data.month, nova_data.day, 
                           nova_data.hour + 2, nova_data.minute)  # +2 horas
            )
            
            adapter.update(event_id, evento_atualizado)
            print(f"✓ {titulo} → {nova_data.strftime('%d/%m/%Y %H:%M')}")
