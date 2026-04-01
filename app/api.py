from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn

from app.config import get_settings
from app.logger_config import setup_logger
from app.processor import APIError
from app.service import enrich_local_users, process_input_file


class LocalUserInput(BaseModel):
    id: str = Field(..., examples=["1"])
    nome: str = Field(..., examples=["Leanne Graham"])
    email: str = Field(..., examples=["sincere@april.biz"])


class EnrichRequest(BaseModel):
    users: list[LocalUserInput]
    save_outputs: bool = False


settings = get_settings()
logger = setup_logger(settings.log_file)

app = FastAPI(
    title="User Enricher API",
    version="1.0.0",
    description="API para enriquecer usuários locais com dados de uma fonte remota.",
)


@app.get("/")
def root() -> dict:
    return {
        "service": "user_enricher",
        "status": "online",
        "docs": "/docs",
    }


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "fallback_habilitado": settings.allow_api_fallback,
        "api_url": settings.api_url,
    }


@app.post("/enrich")
def enrich_users_endpoint(payload: EnrichRequest) -> dict:
    try:
        serialized_users = [
            user.model_dump() if hasattr(user, "model_dump") else user.dict()
            for user in payload.users
        ]
        result = enrich_local_users(
            serialized_users,
            settings,
            save_outputs=payload.save_outputs,
            logger=logger,
        )
        return result
    except (FileNotFoundError, ValueError, APIError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Erro inesperado ao enriquecer usuários via API: %s", exc)
        raise HTTPException(status_code=500, detail="Erro interno ao processar a requisição.") from exc


@app.post("/process-file")
def process_file_endpoint() -> dict:
    try:
        return process_input_file(settings, logger=logger)
    except (FileNotFoundError, ValueError, APIError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Erro inesperado ao processar arquivo configurado: %s", exc)
        raise HTTPException(status_code=500, detail="Erro interno ao processar o arquivo.") from exc


if __name__ == "__main__":
    uvicorn.run("app.api:app", host=settings.app_host, port=settings.app_port, reload=False)
