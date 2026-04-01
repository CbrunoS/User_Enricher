from app.config import get_settings
from app.logger_config import setup_logger
from app.processor import APIError
from app.service import process_input_file


def main() -> None:
    settings = get_settings()
    logger = setup_logger(settings.log_file)
    logger.info("Iniciando processamento")

    try:
        result = process_input_file(settings, logger=logger)
        summary = result["summary"]

        logger.info("Fonte dos usuários remotos: %s", result["remote_source"])
        logger.info("Resumo da execução:")
        logger.info("Total processados: %s", summary["total_processados"])
        logger.info("Encontrados: %s", summary["encontrados"])
        logger.info("Não encontrados: %s", summary["nao_encontrados"])
        logger.info("Emails inválidos: %s", summary["emails_invalidos"])

    except FileNotFoundError as exc:
        logger.error("Erro de arquivo: %s", exc)
    except APIError as exc:
        logger.error("Erro na integração com API: %s", exc)
    except Exception as exc:
        logger.exception("Erro inesperado: %s", exc)


if __name__ == "__main__":
    main()
