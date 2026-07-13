"""Modelos ligeros del dominio LicitaPilot.

Se mantienen como dataclasses tolerantes: cualquier campo que la API añada en el
futuro sigue accesible vía ``.raw`` aunque no tenga atributo tipado.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, List, Optional


def _parse_dt(value: Any) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


@dataclass
class Tender:
    """Una licitación pública."""

    id: int
    title: Optional[str] = None
    status: Optional[str] = None
    contracting_authority: Optional[str] = None
    province: Optional[str] = None
    autonomous_community: Optional[str] = None
    cpv_codes: List[str] = field(default_factory=list)
    budget_amount: Optional[float] = None
    publication_date: Optional[datetime] = None
    deadline_date: Optional[datetime] = None
    awarded_to: Optional[str] = None
    awarded_amount: Optional[float] = None
    source_url: Optional[str] = None
    url: Optional[str] = None
    raw: dict = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, d: dict) -> "Tender":
        return cls(
            id=d.get("id"),
            title=d.get("title"),
            status=d.get("status"),
            contracting_authority=d.get("contracting_authority"),
            province=d.get("province"),
            autonomous_community=d.get("autonomous_community"),
            cpv_codes=list(d.get("cpv_codes") or []),
            budget_amount=d.get("budget_amount"),
            publication_date=_parse_dt(d.get("publication_date")),
            deadline_date=_parse_dt(d.get("deadline_date")),
            awarded_to=d.get("awarded_to"),
            awarded_amount=d.get("awarded_amount"),
            source_url=d.get("source_url"),
            url=d.get("url") or (f"https://licitapilot.com/licitacion/{d.get('id')}" if d.get("id") else None),
            raw=d,
        )

    @property
    def cpv(self) -> Optional[str]:
        return self.cpv_codes[0] if self.cpv_codes else None


@dataclass
class Match:
    """Coincidencia entre una licitación y el perfil del propietario de la clave."""

    match_id: Optional[int]
    status: Optional[str]
    relevance_score: Optional[float]
    ai_relevance_score: Optional[float]
    location_match: Optional[bool]
    matched_keywords: List[str]
    matched_cpv: List[str]
    tender: Tender
    raw: dict = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, d: dict) -> "Match":
        return cls(
            match_id=d.get("match_id"),
            status=d.get("status"),
            relevance_score=d.get("relevance_score"),
            ai_relevance_score=d.get("ai_relevance_score"),
            location_match=d.get("location_match"),
            matched_keywords=list(d.get("matched_keywords") or []),
            matched_cpv=list(d.get("matched_cpv") or []),
            tender=Tender.from_dict(d.get("tender") or {}),
            raw=d,
        )


@dataclass
class Page:
    """Página de resultados con metadatos de paginación."""

    items: list
    total: int
    limit: int
    offset: int

    def __iter__(self):
        return iter(self.items)

    def __len__(self):
        return len(self.items)
