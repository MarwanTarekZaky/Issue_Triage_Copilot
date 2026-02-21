
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
    github_token: str | None = os.getenv('GITHUB_TOKEN')
    repo: str | None = os.getenv('REPO')  # owner/name
    dry_run: bool = os.getenv('DRY_RUN','true').lower() == 'true'
    openai_api_key: str | None = os.getenv('OPENAI_API_KEY')
    openai_model: str = os.getenv('OPENAI_MODEL','gpt-4o-mini')
    db_path: str = os.getenv('DB_PATH','./data/triage.db')

settings = Settings()
