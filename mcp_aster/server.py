"""MCP tool definitions for the Aster server.

Tool functions are plain, MCP-free Python functions returning JSON-friendly dicts so they
can be unit-tested headlessly. :func:`build_server` registers them on a ``FastMCP`` instance
at runtime (the ``mcp`` SDK is imported lazily there).
"""

from __future__ import annotations

from mcp_aster.config import Config
from mcp_aster.core import Analytics
from mcp_aster.core.mock_data import (
    demo_criteria, demo_entries, demo_markets, demo_rank, demo_tasks, demo_wallet,
)

_state: dict = {"config": None}


def _config() -> Config:
    return _state["config"] or Config(demo=True)


def _analytics() -> Analytics:
    c = _config().campaign
    return Analytics(points_per_dollar=c.points_per_dollar,
                     streak_bonus_per_day=c.streak_bonus_per_day,
                     max_streak_bonus=c.max_streak_bonus)


def _resolve_wallet(wallet: str | None) -> str:
    if wallet:
        return wallet
    cfg = _config()
    return cfg.default_wallet.address or demo_wallet()


def _tier_specs():
    # TierSpec exposes .name/.volume, which Analytics duck-types as a Tier.
    return list(_config().campaign.tiers) or demo_tiers_fallback()


def demo_tiers_fallback():  # tiny helper so the module imports even without config tiers
    from mcp_aster.core.models import Tier
    return [Tier("BRONZE", 50_000), Tier("SILVER", 150_000),
            Tier("GOLD", 300_000), Tier("PLATINUM", 600_000)]


# --------------------------------------------------------------------- tools

def get_volume(wallet: str | None = None) -> dict:
    """Today / 7-day / 30-day / campaign volume with current streak."""
    w = _resolve_wallet(wallet)
    a = _analytics()
    entries = demo_entries()
    return {"wallet": w, **a.aggregate(entries), "streak_days": a.streak(entries)}


def get_points(wallet: str | None = None) -> dict:
    """Estimated points with streak bonus breakdown."""
    w = _resolve_wallet(wallet)
    return {"wallet": w, **_analytics().estimate_points(demo_entries())}


def get_rank(wallet: str | None = None) -> dict:
    """Leaderboard position with 24h delta."""
    return demo_rank(_resolve_wallet(wallet))


def get_markets() -> dict:
    """Available Aster trading pairs."""
    return {"markets": demo_markets(), "count": len(demo_markets())}


def get_eligibility(wallet: str | None = None) -> dict:
    """Airdrop tier + satisfied/missing criteria."""
    w = _resolve_wallet(wallet)
    a = _analytics()
    agg = a.aggregate(demo_entries())
    tiers = _tier_specs()
    tasks_done = [t.label for t in demo_tasks() if t.done]
    return {"wallet": w, **a.eligibility(agg["campaign"], tiers, tasks_done, demo_criteria())}


def list_tasks(wallet: str | None = None) -> dict:
    """Farming task checklist with completion state."""
    tasks = demo_tasks()
    return {"wallet": _resolve_wallet(wallet), "tasks": [
        {"label": t.label, "category": t.category, "done": t.done, "hint": t.hint}
        for t in tasks
    ], "done": sum(1 for t in tasks if t.done), "total": len(tasks)}


TOOLS = {
    "get_volume": get_volume,
    "get_points": get_points,
    "get_rank": get_rank,
    "get_markets": get_markets,
    "get_eligibility": get_eligibility,
    "list_tasks": list_tasks,
}


def build_server(config: Config):  # pragma: no cover - requires the mcp SDK
    """Build and return a FastMCP server with all tools registered."""
    from mcp.server.fastmcp import FastMCP  # local import: keeps the SDK optional

    _state["config"] = config
    mcp = FastMCP("aster")
    for name, fn in TOOLS.items():
        mcp.tool(name=name)(fn)
    return mcp
