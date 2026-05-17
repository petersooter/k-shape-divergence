"""
Signal scoring for K-Shape trajectory classification.
Stall and acceleration scores are computed independently
then compared to determine trajectory.
"""

from datetime import date
from typing import Optional


# ── Stall Signals ─────────────────────────────────────────────────────────────

def stall_champion(engagement: Optional[str]) -> int:
    """Champion engagement contributes to stall score."""
    mapping = {"none": 3, "lost": 3, "passive": 1, "active": 0}
    return mapping.get(str(engagement).lower(), 1) if engagement else 3


def stall_milestones(milestones: list, today: Optional[date] = None) -> int:
    """Penalise accounts with no recent or no milestone completions at all."""
    today = today or date.today()
    if not milestones:
        return 3  # No milestones defined = stall signal

    completed = [m for m in milestones if m.get("completed")]
    if not completed:
        return 3

    # Check if any milestone completed in last 30 days
    recent = any(
        (today - date.fromisoformat(str(m["completed"]))).days <= 30
        for m in completed if m.get("completed")
    )
    return 0 if recent else 2


def stall_meeting_quality(trend: Optional[str], avg_30d: Optional[float], streak: Optional[int]) -> int:
    score = 0
    if str(trend).lower() == "down":
        score += 2
    if avg_30d is not None and float(avg_30d) < 5:
        score += 2
    if streak and int(streak) >= 2:
        score += 1
    return score


def stall_interaction(last_interaction: Optional[str], tier: int = 1, today: Optional[date] = None) -> int:
    """Gap threshold is 14 days for Tier 1, 21 days for Tier 2/3."""
    if not last_interaction:
        return 2
    today = today or date.today()
    try:
        days = (today - date.fromisoformat(str(last_interaction))).days
    except ValueError:
        return 2
    threshold = 14 if tier == 1 else 21
    return 2 if days > threshold else 0


def stall_open_items(oldest_days: Optional[int]) -> int:
    return 1 if oldest_days and int(oldest_days) > 30 else 0


# ── Acceleration Signals ──────────────────────────────────────────────────────

def accel_champion(engagement: Optional[str]) -> int:
    return 3 if str(engagement).lower() == "active" else 0


def accel_milestones(milestones: list, today: Optional[date] = None) -> int:
    """Reward recent completions and key milestone completions."""
    today = today or date.today()
    if not milestones:
        return 0

    score = 0
    for m in milestones:
        if not m.get("completed"):
            continue
        try:
            completed_date = date.fromisoformat(str(m["completed"]))
        except ValueError:
            continue
        days_ago = (today - completed_date).days
        if days_ago <= 14:
            score += 2
        name = str(m.get("name", "")).lower()
        if "first use case in production" in name:
            score += 3
        if "value articulated" in name:
            score += 2
    return min(score, 7)


def accel_meeting_quality(trend: Optional[str], avg_30d: Optional[float]) -> int:
    score = 0
    if str(trend).lower() == "up":
        score += 2
    if avg_30d is not None and float(avg_30d) >= 7:
        score += 1
    return score


def accel_expansion(expansion_potential: Optional[str]) -> int:
    return 2 if str(expansion_potential).lower() in ("medium", "high") else 0


def accel_interaction(last_interaction: Optional[str], today: Optional[date] = None) -> int:
    if not last_interaction:
        return 0
    today = today or date.today()
    try:
        days = (today - date.fromisoformat(str(last_interaction))).days
    except ValueError:
        return 0
    return 1 if days <= 7 else 0
