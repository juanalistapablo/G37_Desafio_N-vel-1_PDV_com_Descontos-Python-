import os
from pathlib import Path
from dotenv import load_dotenv


def get_database_config(base_dir: Path) -> dict:
    """Carrega variaveis do .env e retorna a configuracao isolada do MySQL."""
    load_dotenv(base_dir / ".env")

    db_name = os.environ.get("DB_NAME")
    db_user = os.environ.get("DB_USER")
    db_password = os.environ.get("DB_PASSWORD")
    db_host = os.environ.get("DB_HOST", "127.0.0.1")
    db_port = os.environ.get("DB_PORT", "3306")

    if not all([db_name, db_user, db_password]):
        raise ValueError(
            "Variaveis de banco ausentes no .env. Copie .env.example para .env "
            "e preencha DB_NAME, DB_USER e DB_PASSWORD."
        )

    if db_user.strip().lower() == "root":
        raise ValueError(
            "A aplicacao nao pode usar o usuario root do MySQL. "
            "Configure um usuario dedicado em DB_USER no arquivo .env."
        )

    return {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": db_name,
            "USER": db_user,
            "PASSWORD": db_password,
            "HOST": db_host,
            "PORT": db_port,
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }