from typing import Any, Dict, Optional
import requests
from services.config import API_TIMEOUT_SECONDS


class ApiClientError(Exception):
    """Raised when a backend API call fails."""


class ApiClient:
    def __init__(self, base_url: str, timeout: int = API_TIMEOUT_SECONDS):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = f"{self.base_url}{path}"
        try:
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise ApiClientError(f"GET {url} failed: {exc}") from exc

    def post(
        self,
        path: str,
        payload: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        try:
            if files:
                response = requests.post(url, data=payload, files=files, timeout=self.timeout)
            else:
                response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise ApiClientError(f"POST {url} failed: {exc}") from exc
