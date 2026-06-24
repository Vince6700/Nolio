import os
from pathlib import Path

from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

CLIENT_ID = os.environ["NOLIO_CLIENT_ID"]
CLIENT_SECRET = os.environ["NOLIO_CLIENT_SECRET"]
REDIRECT_URI = os.environ.get("NOLIO_REDIRECT_URI", "http://localhost:8765/callback")
TOKEN_PATH = Path(os.environ.get("NOLIO_TOKEN_PATH", "~/.nolio/tokens.json")).expanduser()
CALLBACK_PORT = 8765
BASE_URL = "https://www.nolio.io/api"
