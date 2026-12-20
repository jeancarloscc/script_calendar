import csv
import json
import os
from datetime import datetime
from pathlib import Path

import yaml
from google import genai
from google.genai import types
from pydantic import BaseModel


class AiExtractionError(RuntimeError):
    pass

class AiEvent(BaseModel):
    title: str
    start: str
    end: str | None = None
    description: str | None = None


def load_llm_config(path: str = "configs/llm.yaml") -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        if not isinstance(raw, dict):
            raise ValueError(f"Config da LLM invalida: {raw}")
        prompt = Path(raw["prompt_file"]).read_text(encoding="utf-8")
        return {
            "model": raw["model"],
            "temperature": float(raw.get("temperature", 0.0)),
            "thinking_level": raw["thinking_level"],
            "prompt": prompt,
        }
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValueError) as exc:
        raise AiExtractionError(f"Immpossivel carregar config da LLM de {path}: {exc}") from exc

def extract_rows_with_ai(pdf_path: str, config: dict) -> list[dict[str, str]]:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise AiExtractionError("GEMINI_API_KEY não definido no ambiente. " \
        "Cria um arquivo .env com a chave da API do Gemini. Cria uma chave em https://console.cloud.google.com/genai/keys")

    pdf_bytes = Path(pdf_path).read_bytes()
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=config["model"],
            contents=[types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"), config["prompt"]],
            config=types.GenerateContentConfig(
                temperature=config["temperature"],
                thinking_config=types.ThinkingConfig(thinking_level=config["thinking_level"]),
                response_mime_type="application/json",
                response_schema=list[AiEvent],
            ),
        )
        data = json.loads(response.text or "")
    except Exception as exc:
        raise AiExtractionError(f"Erro ao extrair eventos do PDF com a LLM: {exc}") from exc

    if not isinstance(data, list) or not data:
        raise AiExtractionError(f"Gemini retornou nenhum evento válido: {data}")
    try:
        return [
            {
                "title": str(item["title"]).strip(),
                "start": str(item["start"]).strip(),
                "end": (item.get("end") or "").strip(),
                "description": (item.get("description") or "").strip(),
            }
            for item in data
        ]
    except (TypeError, KeyError, AttributeError) as exc:
        raise AiExtractionError(f"Erro ao processar eventos extraídos: {exc}") from exc


def _is_valid(row: dict[str, str]) -> bool:
    try:
        start = datetime.fromisoformat(row["start"])
        end = datetime.fromisoformat(row["end"]) if row["end"] else start
    except ValueError:
        return False

    if start.tzinfo or end.tzinfo:
        return False
    return bool(row["title"]) and end >= start

def split_valid_rows(rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    valid = [row for row in rows if _is_valid(row=row)]
    invalid = [row for row in rows if not _is_valid(row=row)]
    return valid, invalid

def write_event_csv(rows: list[dict[str, str]], path: str)-> None:
    with open(path, "x", newline="", encoding="utf-8") as f:
        write = csv.DictWriter(f, fieldnames=["title", "start", "end", "description"])
        write.writeheader()
        write.writerows(rows)