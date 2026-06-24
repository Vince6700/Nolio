import requests

from . import auth, config


def get(endpoint: str, params: dict = None) -> dict | list:
    token = auth.get_valid_token()
    response = requests.get(
        f"{config.BASE_URL}{endpoint}",
        headers={"Authorization": f"Bearer {token}"},
        params={k: v for k, v in (params or {}).items() if v is not None},
    )
    _raise_for_status(response)
    return response.json()


def post(endpoint: str, payload: dict = None) -> dict | list:
    token = auth.get_valid_token()
    response = requests.post(
        f"{config.BASE_URL}{endpoint}",
        headers={"Authorization": f"Bearer {token}"},
        json={k: v for k, v in (payload or {}).items() if v is not None},
    )
    _raise_for_status(response)
    return response.json()


def _raise_for_status(response: requests.Response):
    if response.ok:
        return
    if "application/json" in response.headers.get("content-type", ""):
        detail = response.json().get("detail", response.text)
    else:
        detail = response.text
    raise RuntimeError(f"{response.status_code}: {detail}")
