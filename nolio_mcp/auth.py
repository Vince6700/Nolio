import json
import secrets
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

import requests

from . import config

_callback_result: dict = {}


class _CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        params = parse_qs(urlparse(self.path).query)
        _callback_result["code"] = params.get("code", [None])[0]
        _callback_result["state"] = params.get("state", [None])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"<h1>Authentication successful. You can close this tab.</h1>")

    def log_message(self, format, *args):
        pass


def login() -> str:
    state = secrets.token_urlsafe(32)
    params = {
        "client_id": config.CLIENT_ID,
        "response_type": "code",
        "redirect_uri": config.REDIRECT_URI,
        "state": state,
    }
    url = f"{config.BASE_URL}/authorize/?{urlencode(params)}"

    server = HTTPServer(("localhost", config.CALLBACK_PORT), _CallbackHandler)
    server.timeout = 120

    webbrowser.open(url)

    _callback_result.clear()
    server.handle_request()
    server.server_close()

    if not _callback_result.get("code"):
        raise RuntimeError("Authentication timed out or was cancelled.")
    if _callback_result["state"] != state:
        raise RuntimeError("State mismatch — possible CSRF, aborting.")

    response = requests.post(
        f"{config.BASE_URL}/token/",
        data={
            "grant_type": "authorization_code",
            "code": _callback_result["code"],
            "redirect_uri": config.REDIRECT_URI,
        },
        auth=(config.CLIENT_ID, config.CLIENT_SECRET),
    )
    response.raise_for_status()
    _save_tokens(response.json())
    return "Authentication successful. Tokens saved."


def get_valid_token() -> str:
    tokens = _load_tokens()
    if time.time() >= tokens.get("expires_at", 0) - 60:
        tokens = _refresh(tokens["refresh_token"])
    return tokens["access_token"]


def _refresh(refresh_token: str) -> dict:
    response = requests.post(
        f"{config.BASE_URL}/token/",
        data={"grant_type": "refresh_token", "refresh_token": refresh_token},
        auth=(config.CLIENT_ID, config.CLIENT_SECRET),
    )
    if response.status_code == 400:
        raise RuntimeError("Re-authentication required. Run nolio_auth.")
    response.raise_for_status()
    tokens = response.json()
    _save_tokens(tokens)
    return tokens


def _save_tokens(tokens: dict):
    data = {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "expires_at": int(time.time()) + tokens.get("expires_in", 86400),
    }
    config.TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.TOKEN_PATH.write_text(json.dumps(data, indent=2))


def _load_tokens() -> dict:
    if not config.TOKEN_PATH.exists():
        raise RuntimeError("Not authenticated. Run nolio_auth first.")
    return json.loads(config.TOKEN_PATH.read_text())
