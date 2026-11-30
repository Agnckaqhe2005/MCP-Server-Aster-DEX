"""Volume aggregation + points estimation + tier logic for Aster — pure, no MCP import."""

from __future__ import annotations

from datetime import date, timedelta

from mcp_aster.core.models import Tier, VolumeEntry, today_utc


class Analytics:
    def __init__(self, points_per_dollar: float = 2.0,
                 streak_bonus_per_day: float = 0.05,
                 max_streak_bonus: float = 0.50) -> None:
        self.points_per_dollar = points_per_dollar
        self.streak_bonus_per_day = streak_bonus_per_day
        self.max_streak_bonus = max_streak_bonus

    def aggregate(self, entries: list[VolumeEntry], *, today: date | None = None) -> dict:
        today = today or today_utc()
        by_day: dict[date, float] = {}
        for e in entries:
            by_day[e.day] = by_day.get(e.day, 0.0) + e.volume_usd
        today_vol = by_day.get(today, 0.0)
        vol_7 = sum(v for d, v in by_day.items() if today - timedelta(days=7) < d <= today)
        vol_30 = sum(v for d, v in by_day.items() if today - timedelta(days=30) < d <= today)
        campaign = sum(by_day.values())
        return {"today": today_vol, "vol_7d": vol_7, "vol_30d": vol_30, "campaign": campaign}

    def streak(self, entries: list[VolumeEntry], *, today: date | None = None) -> int:
        today = today or today_utc()
        days = {e.day for e in entries if e.volume_usd > 0}
        run, d = 0, today
        while d in days:
            run += 1
            d -= timedelta(days=1)
        return run

    def estimate_points(self, entries: list[VolumeEntry]) -> dict:
        agg = self.aggregate(entries)
        base = agg["campaign"] * self.points_per_dollar
        streak_days = self.streak(entries)
        bonus_pct = min(self.max_streak_bonus, streak_days * self.streak_bonus_per_day)
        return {
            "total_points": base * (1.0 + bonus_pct),
            "base_points": base,
            "streak_days": streak_days,
            "streak_bonus_pct": bonus_pct,
            "campaign_volume": agg["campaign"],
        }

    @staticmethod
    def tier_for(volume: float, tiers: list[Tier]) -> dict:
        ordered = sorted(tiers, key=lambda t: t.volume)
        current: Tier | None = None
        nxt: Tier | None = None
        for t in ordered:
            if volume >= t.volume:
                current = t
            elif nxt is None:
                nxt = t
        if current is None and ordered:
            target = ordered[0].volume
            progress = (volume / target) if target else 0.0
        elif nxt is not None:
            base, target = current.volume, nxt.volume
            progress = (volume - base) / (target - base) if target > base else 1.0
        else:
            progress = 1.0
        return {
            "tier": current.name if current else None,
            "next_tier": nxt.name if nxt else None,
            "progress_pct": round(max(0.0, min(1.0, progress)) * 100, 1),
            "volume": volume,
        }

    @staticmethod
    def eligibility(volume: float, tiers: list[Tier],
                    tasks_done: list[str], criteria: list[str]) -> dict:
        tier_info = Analytics.tier_for(volume, tiers)
        satisfied: list[str] = []
        missing: list[str] = []
        for c in criteria:
            low = c.lower()
            auto = any(t.name.lower() in low and volume >= t.volume for t in tiers)
            if c in tasks_done or auto:
                satisfied.append(c)
            else:
                missing.append(c)
        return {**tier_info, "satisfied": satisfied, "missing": missing}
