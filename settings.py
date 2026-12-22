from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

import os


load_dotenv(Path(__file__).parent / ".env")

db_name = os.environ["LOCAL_DB_NAME"]
db_password = quote_plus(os.environ["LOCAL_DB_PASSWORD"])
db_port = os.environ["LOCAL_DB_PORT"]
app_env = os.environ["APP_ENVIRONMENT"]

DATABASE_URL = (
    f"postgresql+psycopg://postgres:{db_password}@{app_env}:{db_port}/{db_name}"
)