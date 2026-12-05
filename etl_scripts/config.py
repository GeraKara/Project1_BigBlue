import os
from dotenv import load_dotenv

load_dotenv()  # διαβάζει το .env

API_URL = "https://data.montgomerycountymd.gov/resource/v76h-r7br.json"
APP_TOKEN = os.getenv("APP_TOKEN", "")
YEAR = int(os.getenv("YEAR", 2025))
PAGE_SIZE = int(os.getenv("PAGE_SIZE", 1000))
MAX_ROWS_PER_QUARTER = int(os.getenv("MAX_ROWS_PER_QUARTER", 5000))

RAW_DIR = "data/source"
PROCESSED_DIR = "data/processed"

DB_URL = (
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5432')}/{os.getenv('DB_NAME')}"
)