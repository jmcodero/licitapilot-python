"""Excepciones del cliente de LicitaPilot."""
from __future__ import annotations


class LicitaPilotError(Exception):
    """Error base del SDK."""


class APIError(LicitaPilotError):
    """La API respondió con un código de error."""

    def __init__(self, status_code: int, message: str, payload: dict | None = None):
        self.status_code = status_code
        self.payload = payload or {}
        super().__init__(f"[{status_code}] {message}")


class AuthRequiredError(LicitaPilotError):
    """La operación necesita una API key (desde el plan Profesional)."""

    def __init__(self, message: str = "Esta operación requiere una API key. "
                 "Consíguela en https://licitapilot.com (desde el plan Profesional)."):
        super().__init__(message)
