"""Deterministic demo dataset for ``--demo`` mode."""

from __future__ import annotations

from datetime import date, timedelta

from mcp_aster.core.models import Task, Tier, VolumeEntry, today_utc

_WALLET = "0x42aabbccddeeff00112233445566778899aabbcc"

_TIERS = [
    Tier("BRONZE", 50_000), Tier("SILVER", 150_000),
    Tier("GOLD", 300_000), Tier("PLATINUM", 600_000),
]

_TASKS = [
    Task("connect_wallet", "Wallet connected", "social", True),
    Task("follow_socials", "Follow @aster_fi", "social", True),
    Task("join_discord", "Join Aster Discord", "social", False),
    Task("volume_bronze", "Reach BRONZE volume tier", "volume", True),
    Task("volume_silver", "Reach SILVER volume tier", "volume", True),
    Task("volume_gold", "Reach GOLD volume tier", "volume", False),
    Task("liquidity_30d", "Provide liquidity for 30 days", "liquidity", False),
    Task("refer_3", "Refer 3 friends", "referral", False),
]

_CRITERIA = [
    "Volume ≥ $50k", "Volume ≥ $150k", "Volume ≥ $250k",
    "7-day activity streak", "Provide liquidity 30d", "Refer 3 friends",
]

_MARKETS = [
    {"symbol": "BNB-USDT", "chain": "bnb", "volume_24h": 4_120_000},
    {"symbol": "BTCB-USDT", "chain": "bnb", "volume_24h": 2_810_000},
    {"symbol": "ETH-USDC", "chain": "base", "volume_24h": 1_640_000},
    {"symbol": "cbBTC-USDC", "chain": "base", "volume_24h": 980_000},
]


def demo_wallet() -> str:
    return _WALLET


def demo_tiers() -> list[Tier]:
    return list(_TIERS)


def demo_tasks() -> list[Task]:
    return list(_TASKS)


def demo_criteria() -> list[str]:
    return list(_CRITERIA)


def demo_markets() -> list[dict]:
    return [dict(m) for m in _MARKETS]


def demo_entries(days: int = 41) -> list[VolumeEntry]:
    today = today_utc()
    out: list[VolumeEntry] = []
    state = 1337
    for i in range(days):
        state = (1664525 * state + 1013904223) & 0x7FFFFFFF
        rnd = state / 0x7FFFFFFF
        day = today - timedelta(days=days - 1 - i)
        vol = 2000 + rnd * 4500
        if rnd > 0.85:
            vol += 3000
        out.append(VolumeEntry(day=day, volume_usd=round(vol, 2)))
    return out


def demo_rank(wallet: str) -> dict:
    return {"wallet": wallet, "rank": 1284, "rank_delta_24h": 38, "direction": "up"}
