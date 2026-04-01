import json
import logging
import re
import time
from datetime import datetime
from pathlib import Path

import requests


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
LOGGER = logging.getLogger("user_enricher")


class APIError(Exception):
    """Erro personalizado para falhas na API."""


def normalize_email(value: str) -> str:
    return value.strip().lower()


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_PATTERN.match(email.strip()))


def load_users_from_json(file_path: str | Path) -> list[dict]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Arquivo de fallback não encontrado: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(f"Arquivo de fallback inválido: {path}")

    return data


def fetch_users_from_api(
    url: str,
    retries: int = 3,
    timeout: int = 5,
    fallback_path: str | Path | None = None,
    allow_fallback: bool = True,
) -> tuple[list[dict], str]:
    last_error = None

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(
                url,
                timeout=timeout,
                headers={"Accept": "application/json", "User-Agent": "user-enricher/1.0"},
            )
            response.raise_for_status()
            return response.json(), "remote_api"
        except requests.RequestException as exc:
            last_error = exc
            if attempt == retries:
                break
            time.sleep(1)

    if allow_fallback and fallback_path is not None:
        fallback_users = load_users_from_json(fallback_path)
        LOGGER.warning(
            "Falha ao consultar a API remota após %s tentativas. Usando fallback local em %s. Erro: %s",
            retries,
            fallback_path,
            last_error,
        )
        return fallback_users, "local_fallback"

    raise APIError(f"Falha após {retries} tentativas: {last_error}") from last_error


def enrich_users(local_users: list[dict], api_users: list[dict]) -> list[dict]:
    api_users_by_email = {
        normalize_email(str(user.get("email", ""))): user
        for user in api_users
        if str(user.get("email", "")).strip()
    }

    enriched = []

    for user in local_users:
        user_id = str(user.get("id", "")).strip()
        user_name = str(user.get("nome", "")).strip()
        raw_email = str(user.get("email", "")).strip()
        processed_at = datetime.now().isoformat()

        if not is_valid_email(raw_email):
            enriched.append({
                "id_arquivo": user_id,
                "nome_arquivo": user_name,
                "email": raw_email,
                "status": "email_invalido",
                "empresa": None,
                "cidade": None,
                "telefone": None,
                "processed_at": processed_at,
            })
            continue

        email = normalize_email(raw_email)
        api_match = api_users_by_email.get(email)

        if api_match:
            enriched.append({
                "id_arquivo": user_id,
                "nome_arquivo": user_name,
                "email": raw_email,
                "status": "encontrado",
                "empresa": api_match.get("company", {}).get("name"),
                "cidade": api_match.get("address", {}).get("city"),
                "telefone": api_match.get("phone"),
                "processed_at": processed_at,
            })
        else:
            enriched.append({
                "id_arquivo": user_id,
                "nome_arquivo": user_name,
                "email": raw_email,
                "status": "nao_encontrado",
                "empresa": None,
                "cidade": None,
                "telefone": None,
                "processed_at": processed_at,
            })

    return enriched
