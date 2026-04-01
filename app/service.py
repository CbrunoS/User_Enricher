import logging

from app.config import Settings
from app.processor import enrich_users, fetch_users_from_api
from app.reader import read_csv
from app.writer import write_csv, write_json


def summarize_users(enriched_users: list[dict]) -> dict[str, int]:
    return {
        "total_processados": len(enriched_users),
        "encontrados": sum(1 for user in enriched_users if user["status"] == "encontrado"),
        "nao_encontrados": sum(1 for user in enriched_users if user["status"] == "nao_encontrado"),
        "emails_invalidos": sum(1 for user in enriched_users if user["status"] == "email_invalido"),
    }


def persist_outputs(enriched_users: list[dict], settings: Settings) -> None:
    not_found_users = [
        user for user in enriched_users
        if user["status"] == "nao_encontrado"
    ]

    write_json(enriched_users, str(settings.output_json))
    write_csv(enriched_users, str(settings.output_csv))
    write_json(not_found_users, str(settings.output_not_found_json))


def enrich_local_users(
    local_users: list[dict],
    settings: Settings,
    save_outputs: bool = False,
    logger: logging.Logger | None = None,
) -> dict:
    logger = logger or logging.getLogger("user_enricher")

    api_users, remote_source = fetch_users_from_api(
        settings.api_url,
        retries=settings.api_retries,
        timeout=settings.api_timeout,
        fallback_path=settings.api_fallback_file,
        allow_fallback=settings.allow_api_fallback,
    )

    enriched_users = enrich_users(local_users, api_users)
    summary = summarize_users(enriched_users)

    if save_outputs:
        persist_outputs(enriched_users, settings)
        logger.info("Arquivos de saída gerados com sucesso")

    return {
        "remote_source": remote_source,
        "summary": summary,
        "users": enriched_users,
    }


def process_input_file(settings: Settings, logger: logging.Logger | None = None) -> dict:
    logger = logger or logging.getLogger("user_enricher")
    local_users = read_csv(str(settings.input_csv))
    logger.info("Arquivo CSV lido com sucesso. Total de registros: %s", len(local_users))
    return enrich_local_users(local_users, settings, save_outputs=True, logger=logger)
