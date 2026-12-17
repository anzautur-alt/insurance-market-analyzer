"""
Конфигурация страниц страховых конкурентов (TASK-01 / TASK-04).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse


@dataclass(frozen=True)
class CompetitorSite:
    site_id: str
    company_name: str
    product_flat_url: str
    product_house_url: str
    extra_wait_seconds: float = 2.0
    dismiss_selectors: tuple[str, ...] = field(default_factory=tuple)
    scroll_before_screenshot: bool = False


COMPETITOR_SITES: tuple[CompetitorSite, ...] = (
    CompetitorSite(
        site_id="reso",
        company_name="РЕСО-Гарантия",
        product_flat_url="https://reso.ru/individual/property/flat/",
        product_house_url="https://reso.ru/individual/property/reso-dom/",
        extra_wait_seconds=3.0,
        dismiss_selectors=(
            "button.cookie-accept",
            "[data-testid='cookie-accept']",
            ".cookies button",
        ),
    ),
    CompetitorSite(
        site_id="ingosstrakh",
        company_name="Ингосстрах",
        product_flat_url="https://www.ingos.ru/property/flat",
        product_house_url="https://www.ingos.ru/property/house",
        extra_wait_seconds=3.0,
        dismiss_selectors=(
            "button[class*='cookie']",
            ".cookie-warning button",
            "#cookie-accept",
        ),
        scroll_before_screenshot=True,
    ),
    CompetitorSite(
        site_id="alfastrah",
        company_name="АльфаСтрахование",
        product_flat_url="https://www.alfastrah.ru/individuals/housing/flat/",
        product_house_url="https://www.alfastrah.ru/individuals/housing/house/",
        extra_wait_seconds=3.0,
        dismiss_selectors=(
            ".cookie-notification button",
            "button[data-test='cookie-accept']",
            ".cookies__btn",
        ),
    ),
)


def _normalize_host(host: str) -> str:
    host = (host or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def resolve_site_for_url(url: str) -> Optional[CompetitorSite]:
    """Найти конфиг конкурента по хосту URL."""
    try:
        host = _normalize_host(urlparse(url).netloc)
    except Exception:
        return None
    if not host:
        return None
    for site in COMPETITOR_SITES:
        for candidate in (site.product_flat_url, site.product_house_url):
            chost = _normalize_host(urlparse(candidate).netloc)
            if host == chost or host.endswith("." + chost):
                return site
    return None


def list_competitor_urls(property_kind: str = "flat") -> list[dict]:
    """Список URL для API/документации."""
    key = "product_flat_url" if property_kind == "flat" else "product_house_url"
    return [
        {
            "site_id": s.site_id,
            "company_name": s.company_name,
            "property_kind": property_kind,
            "url": getattr(s, key),
        }
        for s in COMPETITOR_SITES
    ]