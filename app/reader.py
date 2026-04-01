import csv
from pathlib import Path


def read_csv(file_path: str) -> list[dict]:
    path = Path(file_path)
    required_columns = {"id", "nome", "email"}

    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")

    with path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError(f"CSV vazio ou sem cabeçalho: {file_path}")

        reader.fieldnames = [field.strip() for field in reader.fieldnames]
        missing_columns = required_columns.difference(reader.fieldnames)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"Colunas obrigatórias ausentes no CSV: {missing}")

        rows = []
        for row in reader:
            cleaned_row = {
                key.strip(): value.strip() if isinstance(value, str) else value
                for key, value in row.items()
                if key is not None
            }

            if not any(cleaned_row.values()):
                continue

            rows.append(cleaned_row)

        return rows
