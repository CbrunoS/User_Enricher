from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import os


def _as_bool(value: str, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _resolve_path(base_dir: Path, value: str, default: str) -> Path:
    path = Path(value or default)
    if path.is_absolute():
        return path
    return (base_dir / path).resolve()


@dataclass(slots=True)
class Settings:
    base_dir: Path
    input_csv: Path
    output_json: Path
    output_csv: Path
    output_not_found_json: Path
    log_file: Path
    api_url: str
    api_timeout: int
    api_retries: int
    api_fallback_file: Path
    allow_api_fallback: bool
    app_host: str
    app_port: int


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    base_dir = Path(__file__).resolve().parent.parent

    return Settings(
        base_dir=base_dir,
        input_csv=_resolve_path(base_dir, os.getenv("USER_ENRICHER_INPUT_CSV", ""), "data/entrada.csv"),
        output_json=_resolve_path(base_dir, os.getenv("USER_ENRICHER_OUTPUT_JSON", ""), "output/saida.json"),
        output_csv=_resolve_path(base_dir, os.getenv("USER_ENRICHER_OUTPUT_CSV", ""), "output/saida.csv"),
        output_not_found_json=_resolve_path(
            base_dir,
            os.getenv("USER_ENRICHER_OUTPUT_NOT_FOUND_JSON", ""),
            "output/nao_encontrados.json",
        ),
        log_file=_resolve_path(base_dir, os.getenv("USER_ENRICHER_LOG_FILE", ""), "logs/app.log"),
        api_url=os.getenv("USER_ENRICHER_API_URL", "https://jsonplaceholder.typicode.com/users"),
        api_timeout=int(os.getenv("USER_ENRICHER_API_TIMEOUT", "5")),
        api_retries=int(os.getenv("USER_ENRICHER_API_RETRIES", "3")),
        api_fallback_file=_resolve_path(
            base_dir,
            os.getenv("USER_ENRICHER_API_FALLBACK_FILE", ""),
            "data/api_users_fallback.json",
        ),
        allow_api_fallback=_as_bool(os.getenv("USER_ENRICHER_ALLOW_API_FALLBACK"), True),
        app_host=os.getenv("USER_ENRICHER_HOST", "127.0.0.1"),
        app_port=int(os.getenv("USER_ENRICHER_PORT", "8000")),
    )
