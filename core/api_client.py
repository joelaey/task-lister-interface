"""Klien HTTP untuk berkomunikasi dengan API inferensi eksternal (Google Colab + FastAPI).

Aplikasi lokal hanya berperan sebagai frontend client. Seluruh inferensi model
fine-tuned Qwen2.5-1.5B-Instruct + LoRA dijalankan secara remote melalui endpoint:

- ``GET  /health``   — memeriksa status server API
- ``POST /generate`` — menghasilkan pemecahan tugas akademik

Konfigurasi dibaca dari Streamlit secrets (``.streamlit/secrets.toml``) atau
environment variable (``API_URL`` dan ``API_KEY``). Nilai API Key tidak pernah
dicatat di log, pesan error, maupun ditampilkan di UI.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

import requests

DEFAULT_HEALTH_TIMEOUT: tuple[float, float] = (5.0, 10.0)
DEFAULT_GENERATE_TIMEOUT: tuple[float, float] = (10.0, 120.0)

_ENV_URL_KEYS = ("API_URL",)
_ENV_KEY_KEYS = ("API_KEY",)
_BASE_HEADERS = {
    "Accept": "application/json",
    "ngrok-skip-browser-warning": "true",
}


# --------------------------------------------------------------------------------------
# Exception hierarchy
# --------------------------------------------------------------------------------------


class APIClientError(RuntimeError):
    """Error dasar untuk komunikasi dengan API eksternal."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        raw_output: str = "",
        error_type: str = "api_error",
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.raw_output = raw_output
        self.error_type = error_type


class APIConfigurationError(APIClientError):
    """Dilempar ketika API_URL atau API_KEY belum diatur atau tidak valid."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_type="unconfigured")


class APIConnectionError(APIClientError):
    """Dilempar ketika server API tidak dapat dijangkau."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_type="offline")


class APITimeoutError(APIClientError):
    """Dilempar ketika permintaan ke server API melewati batas waktu."""

    def __init__(self, message: str) -> None:
        super().__init__(message, error_type="timeout")


class APIAuthError(APIClientError):
    """Dilempar ketika API Key ditolak (401/403)."""

    def __init__(self, message: str, *, status_code: int = 401) -> None:
        super().__init__(message, status_code=status_code, error_type="auth_error")


class APIResponseError(APIClientError):
    """Dilempar ketika respons server gagal, tidak valid, atau tidak sesuai skema."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        raw_output: str = "",
    ) -> None:
        super().__init__(
            message,
            status_code=status_code,
            raw_output=raw_output,
            error_type="response_error",
        )


# --------------------------------------------------------------------------------------
# Konfigurasi & helper keamanan
# --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class APIConfig:
    """Konfigurasi endpoint eksternal (API Key disimpan internal dan tidak dicetak)."""

    api_url: str
    api_key: str

    @property
    def host(self) -> str:
        parsed = urlparse(self.api_url)
        return parsed.netloc or ""

    @property
    def has_key(self) -> bool:
        return bool(self.api_key)

    def __repr__(self) -> str:
        return f"APIConfig(host={self.host!r}, has_key={self.has_key})"


def _read_streamlit_secret(key: str) -> str:
    """Baca nilai dari ``st.secrets`` tanpa melempar error bila file tidak ada."""
    try:
        import streamlit as st

        value = st.secrets.get(key)
        if value is not None:
            return str(value).strip()
    except Exception:  # noqa: BLE001 - secrets.toml bisa tidak ada saat runtime / tes CLI
        return ""
    return ""


def _read_config_value(keys: tuple[str, ...]) -> str:
    """Prioritas: ``st.secrets`` lalu environment variable."""
    for key in keys:
        val = _read_streamlit_secret(key)
        if val:
            return val
    for key in keys:
        val = os.getenv(key, "").strip()
        if val:
            return val
    return ""


def _normalize_url(raw_url: str) -> str:
    """Normalisasi URL dasar API dan validasi skemanya."""
    url = raw_url.strip().rstrip("/")
    if not url:
        return ""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise APIConfigurationError(
            "Format `API_URL` tidak valid. Gunakan URL lengkap diawali `https://` "
            "(contoh: `https://nama-subdomain.ngrok-free.app`)."
        )
    return url


def get_api_config(*, require_key: bool = True) -> APIConfig:
    """Ambil konfigurasi API dari ``st.secrets`` atau environment variables."""
    raw_url = _read_config_value(_ENV_URL_KEYS)
    api_key = _read_config_value(_ENV_KEY_KEYS)

    missing: list[str] = []
    if not raw_url:
        missing.append("API_URL")
    if require_key and not api_key:
        missing.append("API_KEY")

    if missing:
        names = " dan ".join(f"`{name}`" for name in missing)
        raise APIConfigurationError(
            f"Konfigurasi {names} belum diatur. Tambahkan ke `.streamlit/secrets.toml` "
            "atau set sebagai environment variable."
        )

    api_url = _normalize_url(raw_url)
    return APIConfig(api_url=api_url, api_key=api_key)


def get_public_config_info() -> dict[str, Any]:
    """Informasi konfigurasi aman untuk ditampilkan di UI (tanpa API Key)."""
    raw_url = _read_config_value(_ENV_URL_KEYS)
    api_key = _read_config_value(_ENV_KEY_KEYS)
    host = ""
    scheme = ""
    url_valid = False
    if raw_url:
        parsed = urlparse(raw_url.strip())
        if parsed.scheme in ("http", "https") and parsed.netloc:
            url_valid = True
            host = parsed.netloc
            scheme = parsed.scheme
    return {
        "configured": url_valid and bool(api_key),
        "url_configured": url_valid,
        "key_configured": bool(api_key),
        "host": host,
        "scheme": scheme,
    }


def _sanitize_text(text: str, api_key: str) -> str:
    """Pastikan nilai API Key tidak pernah bocor di pesan error atau detail respons."""
    cleaned = str(text or "")
    if api_key and api_key in cleaned:
        cleaned = cleaned.replace(api_key, "[REDACTED]")
    return cleaned


def _build_headers(api_key: str = "", *, json_body: bool = False) -> dict[str, str]:
    headers = dict(_BASE_HEADERS)
    if json_body:
        headers["Content-Type"] = "application/json"
    if api_key:
        headers["X-API-Key"] = api_key
    return headers


def _extract_server_detail(response: requests.Response, api_key: str) -> str:
    """Ambil pesan error singkat dan aman dari body respons HTTP."""
    try:
        data = response.json()
    except ValueError:
        return ""
    if isinstance(data, dict):
        for key in ("detail", "error", "message"):
            val = data.get(key)
            if isinstance(val, str) and val.strip():
                return _sanitize_text(val.strip(), api_key)[:300]
    return ""


def _is_html_response(response: requests.Response) -> bool:
    content_type = response.headers.get("Content-Type", "").lower()
    if "text/html" in content_type:
        return True
    snippet = (response.text or "").lstrip()[:100].lower()
    return snippet.startswith("<!doctype html") or snippet.startswith("<html")


def _safe_health_details(payload: Any, api_key: str) -> dict[str, Any]:
    """Salin field non-sensitif dari respons ``/health`` untuk ditampilkan di sidebar."""
    if not isinstance(payload, dict):
        return {}
    sensitive_tokens = ("key", "token", "secret", "password", "auth")
    safe: dict[str, Any] = {}
    for key, value in payload.items():
        if any(token in key.lower() for token in sensitive_tokens):
            continue
        if isinstance(value, (str, int, float, bool)):
            safe[key] = _sanitize_text(str(value), api_key) if isinstance(value, str) else value
    return safe


# --------------------------------------------------------------------------------------
# Fungsi publik
# --------------------------------------------------------------------------------------


def check_api_health(
    timeout: tuple[float, float] = DEFAULT_HEALTH_TIMEOUT,
) -> dict[str, Any]:
    """Periksa status ketersediaan server API melalui ``GET /health``.

    Tidak pernah memicu inferensi model dan tidak pernah mengembalikan API Key.
    """
    checked_at = datetime.now().strftime("%H:%M:%S")
    try:
        config = get_api_config(require_key=False)
    except APIConfigurationError as exc:
        return {
            "status": "unconfigured",
            "online": False,
            "status_code": None,
            "message": str(exc),
            "host": "",
            "latency_ms": None,
            "details": {},
            "checked_at": checked_at,
        }

    url = f"{config.api_url}/health"
    headers = _build_headers(config.api_key, json_body=False)

    start = time.perf_counter()
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
    except requests.exceptions.Timeout:
        return {
            "status": "offline",
            "online": False,
            "status_code": None,
            "message": (
                "Koneksi ke server API melewati batas waktu (timeout). "
                "Pastikan Google Colab dan ngrok masih aktif."
            ),
            "host": config.host,
            "latency_ms": None,
            "details": {},
            "checked_at": checked_at,
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "offline",
            "online": False,
            "status_code": None,
            "message": (
                "Tidak dapat terhubung ke server API. Kemungkinan runtime Google Colab "
                "terputus atau URL ngrok sudah berubah."
            ),
            "host": config.host,
            "latency_ms": None,
            "details": {},
            "checked_at": checked_at,
        }
    except requests.exceptions.RequestException as exc:
        return {
            "status": "error",
            "online": False,
            "status_code": None,
            "message": f"Gagal memeriksa status API: {_sanitize_text(str(exc), config.api_key)}",
            "host": config.host,
            "latency_ms": None,
            "details": {},
            "checked_at": checked_at,
        }

    latency_ms = round((time.perf_counter() - start) * 1000)

    if response.status_code == 200:
        if _is_html_response(response):
            return {
                "status": "offline",
                "online": False,
                "status_code": response.status_code,
                "message": (
                    "Server mengembalikan halaman HTML, bukan JSON. "
                    "Periksa kembali URL ngrok dan pastikan FastAPI sedang berjalan."
                ),
                "host": config.host,
                "latency_ms": latency_ms,
                "details": {},
                "checked_at": checked_at,
            }
        try:
            payload = response.json()
        except ValueError:
            return {
                "status": "error",
                "online": False,
                "status_code": response.status_code,
                "message": "Respons `/health` bukan JSON yang valid.",
                "host": config.host,
                "latency_ms": latency_ms,
                "details": {},
                "checked_at": checked_at,
            }
        details = _safe_health_details(payload, config.api_key)
        return {
            "status": "online",
            "online": True,
            "status_code": 200,
            "message": "API online dan siap digunakan.",
            "host": config.host,
            "latency_ms": latency_ms,
            "details": details,
            "checked_at": checked_at,
        }

    if response.status_code in (401, 403):
        return {
            "status": "error",
            "online": False,
            "status_code": response.status_code,
            "message": "API Key tidak valid atau ditolak oleh server (HTTP 401/403).",
            "host": config.host,
            "latency_ms": latency_ms,
            "details": {},
            "checked_at": checked_at,
        }

    if response.status_code in (502, 503, 504):
        return {
            "status": "offline",
            "online": False,
            "status_code": response.status_code,
            "message": (
                f"Server API tidak tersedia (HTTP {response.status_code}). "
                "Kemungkinan runtime Google Colab terputus atau ngrok belum aktif."
            ),
            "host": config.host,
            "latency_ms": latency_ms,
            "details": {},
            "checked_at": checked_at,
        }

    if response.status_code == 404:
        return {
            "status": "offline",
            "online": False,
            "status_code": 404,
            "message": (
                "Endpoint `/health` tidak ditemukan (HTTP 404). "
                "Pastikan URL ngrok sesuai dengan server FastAPI yang aktif."
            ),
            "host": config.host,
            "latency_ms": latency_ms,
            "details": {},
            "checked_at": checked_at,
        }

    detail = _extract_server_detail(response, config.api_key)
    suffix = f" Detail: {detail}" if detail else ""
    return {
        "status": "error",
        "online": False,
        "status_code": response.status_code,
        "message": f"Server API merespons dengan error (HTTP {response.status_code}).{suffix}",
        "host": config.host,
        "latency_ms": latency_ms,
        "details": {},
        "checked_at": checked_at,
    }


def generate_task(
    user_input: str,
    timeout: tuple[float, float] = DEFAULT_GENERATE_TIMEOUT,
) -> dict[str, Any]:
    """Kirim deskripsi tugas ke ``POST /generate`` dan kembalikan hasil terstruktur.

    Mengembalikan dict::

        {
            "success": True,
            "result": <dict | str | None>,
            "raw_output": <str>,
            "payload": <dict>,
        }
    """
    cleaned_input = (user_input or "").strip()
    if not cleaned_input:
        raise APIResponseError("Deskripsi tugas masih kosong. Tulis dulu tugasmu.", status_code=400)

    config = get_api_config(require_key=True)
    url = f"{config.api_url}/generate"
    headers = _build_headers(config.api_key, json_body=True)
    body = {"text": cleaned_input}

    try:
        response = requests.post(url, json=body, headers=headers, timeout=timeout)
    except requests.exceptions.Timeout as exc:
        raise APITimeoutError(
            "Permintaan ke server AI melewati batas waktu (timeout). "
            "Model mungkin sedang sibuk atau runtime Google Colab melambat — coba lagi beberapa saat lagi."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise APIConnectionError(
            "Tidak dapat terhubung ke server AI di Google Colab. "
            "Pastikan runtime Colab aktif dan URL ngrok di konfigurasi masih berlaku."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise APIClientError(
            f"Terjadi kesalahan jaringan saat menghubungi API: {_sanitize_text(str(exc), config.api_key)}"
        ) from exc

    status_code = response.status_code
    if status_code in (401, 403):
        raise APIAuthError(
            "Autentikasi gagal (HTTP "
            f"{status_code}). Periksa kembali nilai `API_KEY` pada konfigurasi aplikasi.",
            status_code=status_code,
        )
    if status_code == 400:
        detail = _extract_server_detail(response, config.api_key)
        extra = f" ({detail})" if detail else ""
        raise APIResponseError(
            f"Input tidak valid (HTTP 400){extra}. Periksa deskripsi tugasmu lalu coba lagi.",
            status_code=400,
        )
    if status_code == 422:
        detail = _extract_server_detail(response, config.api_key)
        extra = f" ({detail})" if detail else ""
        raise APIResponseError(
            f"Format permintaan ditolak oleh server (HTTP 422){extra}.",
            status_code=422,
        )
    if status_code == 404:
        raise APIConnectionError(
            "Endpoint `/generate` tidak ditemukan (HTTP 404). "
            "URL ngrok mungkin sudah berubah atau server FastAPI belum dijalankan."
        )
    if status_code in (502, 503, 504):
        raise APIConnectionError(
            f"Server AI sedang tidak tersedia (HTTP {status_code}). "
            "Kemungkinan runtime Google Colab terputus atau ngrok tunnel mati."
        )
    if status_code >= 500:
        detail = _extract_server_detail(response, config.api_key)
        extra = f" Detail: {detail}" if detail else ""
        raise APIResponseError(
            f"Terjadi kesalahan internal pada server AI (HTTP {status_code}).{extra}",
            status_code=status_code,
        )
    if status_code < 200 or status_code >= 300:
        detail = _extract_server_detail(response, config.api_key)
        extra = f" Detail: {detail}" if detail else ""
        raise APIResponseError(
            f"Server AI mengembalikan status HTTP tidak terduga ({status_code}).{extra}",
            status_code=status_code,
        )

    if _is_html_response(response):
        raise APIResponseError(
            "Respons dari server berupa HTML, bukan JSON. "
            "Pastikan URL ngrok mengarah langsung ke FastAPI yang aktif.",
            status_code=status_code,
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise APIResponseError(
            "Respons server API bukan JSON yang valid.",
            status_code=status_code,
            raw_output=_sanitize_text(response.text or "", config.api_key)[:4000],
        ) from exc

    if not isinstance(payload, dict):
        raise APIResponseError(
            "Format respons JSON dari server API tidak sesuai (diharapkan objek JSON).",
            status_code=status_code,
            raw_output=_sanitize_text(response.text or "", config.api_key)[:4000],
        )

    raw_output_val = payload.get("raw_output")
    raw_output = (
        _sanitize_text(raw_output_val, config.api_key)
        if isinstance(raw_output_val, str)
        else ""
    )

    if payload.get("success") is False:
        err_msg = ""
        for key in ("error", "detail", "message"):
            val = payload.get(key)
            if isinstance(val, str) and val.strip():
                err_msg = _sanitize_text(val.strip(), config.api_key)
                break
        if err_msg or not raw_output:
            message = (
                f"Server AI melaporkan kegagalan saat memproses tugas: {err_msg}"
                if err_msg
                else "Server AI melaporkan kegagalan saat memproses tugas (`success: false`)."
            )
            raise APIResponseError(message, status_code=status_code, raw_output=raw_output)

        # Server Colab kadang mengembalikan success=false & result=null ketika keluaran
        # model berbentuk teks bernomor (bukan JSON), namun tetap mengirim raw_output asli.
        return {
            "success": False,
            "result": payload.get("result"),
            "raw_output": raw_output,
            "payload": payload,
            "fallback_from_raw": True,
        }

    if "result" in payload:
        result = payload.get("result")
    else:
        # Handle kasus server mengembalikan objek hasil tugas secara langsung tanpa wrapper.
        result = payload

    if result is None and not raw_output:
        raise APIResponseError(
            "Respons API tidak mengandung field `result` maupun `raw_output`.",
            status_code=status_code,
        )

    return {
        "success": True,
        "result": result,
        "raw_output": raw_output,
        "payload": payload,
    }
