"""
Market data integration layer.

Uses yfinance (unofficial Yahoo Finance client) for:
  - symbol search (search())
  - latest price lookups (get_price())

This module is intentionally isolated so the data source can be swapped later
(e.g. for a paid provider like Alpha Vantage / IEX / Polygon) without touching
the rest of the app. All functions degrade gracefully (return None / []) if
the network call fails, so a temporarily-unreachable market data API never
takes down the rest of the API.
"""
import logging
from typing import List, Optional

import httpx

from .schemas import AssetSearchResult
from .models import AssetType

logger = logging.getLogger("market_data")

YF_SEARCH_URL = "https://query2.finance.yahoo.com/v1/finance/search"
_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; FinanceSuperApp/1.0)"}


def search_symbols(query: str, limit: int = 10) -> List[AssetSearchResult]:
    """Search for tickers by name/symbol. Returns [] on any failure."""
    if not query or len(query.strip()) < 1:
        return []
    try:
        with httpx.Client(timeout=5.0, headers=_HEADERS) as client:
            resp = client.get(YF_SEARCH_URL, params={"q": query, "quotesCount": limit, "newsCount": 0})
            resp.raise_for_status()
            data = resp.json()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Symbol search failed for %r: %s", query, exc)
        return []

    results: List[AssetSearchResult] = []
    for quote in data.get("quotes", [])[:limit]:
        symbol = quote.get("symbol")
        if not symbol:
            continue
        quote_type = (quote.get("quoteType") or "EQUITY").upper()
        asset_type = {
            "EQUITY": AssetType.stock,
            "ETF": AssetType.etf,
            "MUTUALFUND": AssetType.mutual_fund,
            "CRYPTOCURRENCY": AssetType.crypto,
            "BOND": AssetType.bond,
        }.get(quote_type, AssetType.stock)

        results.append(
            AssetSearchResult(
                symbol=symbol,
                name=quote.get("shortname") or quote.get("longname") or symbol,
                exchange=quote.get("exchange"),
                asset_type=asset_type,
                currency=quote.get("currency", "USD") or "USD",
            )
        )
    return results


def get_price(symbol: str) -> Optional[dict]:
    """
    Fetch the latest price for a symbol.
    Returns {"price": float, "currency": str, "day_change_pct": float} or None.
    """
    try:
        import yfinance as yf

        ticker = yf.Ticker(symbol)
        fast = ticker.fast_info
        price = fast.get("lastPrice") or fast.get("last_price")
        prev_close = fast.get("previousClose") or fast.get("previous_close")
        currency = fast.get("currency", "USD") or "USD"
        if price is None:
            return None
        day_change_pct = None
        if prev_close:
            day_change_pct = round(((price - prev_close) / prev_close) * 100, 2)
        return {"price": float(price), "currency": currency, "day_change_pct": day_change_pct}
    except Exception as exc:  # noqa: BLE001
        logger.warning("Price fetch failed for %r: %s", symbol, exc)
        return None
