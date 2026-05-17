"""
K-Shape trajectory classifier.

Computes stall and acceleration scores independently,
then classifies accounts as: accelerating | stalling | neutral | implemented.

Only applies to accounts where implementation_status != 'Implemented'.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional

from .signals import (
    stall_champion, stall_milestones, stall_meeting_quality,
    stall_interaction, stall_open_items,
    accel_champion, accel_milestones, accel_meeting_quality,
    accel_expansion, accel_interaction,
)
from .interventions import get_intervention


DIVERGENCE_THRESHOLD = 3  # Net score required to classify as stalling or accelerating


@dataclass
class TrajectoryResult:
    account_name: str
    trajectory: str           # accelerating | stalling | neutral | implemented
    stall_score: int
    accel_score: int
    net_score: int            # accel - stall (negative = stalling)
    stall_drivers: List[str]
    accel_drivers: List[str]
    intervention: Optional[str]
    classified_at: date = field(default_factory=date.today)

    @property
    def is_at_risk(self) -> bool:
        return self.trajectory == "stalling"

    def as_dict(self) -> dict:
        return {
            "account_name":  self.account_name,
            "trajectory":    self.trajectory,
            "stall_score":   self.stall_score,
            "accel_score":   self.accel_score,
            "net_score":     self.net_score,
            "stall_drivers": ", ".join(self.stall_drivers),
            "accel_drivers": ", ".join(self.accel_drivers),
            "intervention":  self.intervention,
            "classified_at": str(self.classified_at),
        }


def classify_account(account: dict, today: Optional[date] = None) -> TrajectoryResult:
    """
    Classify a single account's implementation trajectory.

    Expected keys in `account`:
      account_name            str
      implementation_status   str  ("Not Started" | "In Progress" | "Stalled" | "Implemented")
      champion_engagement     str  ("active" | "passive" | "lost" | "none")
      milestones              list of {"name": str, "completed": str|None}
      meeting_quality_trend   str  ("up" | "down" | "stable")
      meeting_quality_avg_30d float
      low_value_streak        int
      last_interaction        str  (ISO date)
      tier                    int  (1 | 2 | 3)
      oldest_open_item_days   int
      expansion_potential     str  ("low" | "medium" | "high")
    """
    today = today or date.today()

    # Short-circuit for implemented accounts
    if str(account.get("implementation_status", "")).lower() == "implemented":
        return TrajectoryResult(
            account_name=account.get("account_name", "Unknown"),
            trajectory="implemented",
            stall_score=0, accel_score=0, net_score=0,
            stall_drivers=[], accel_drivers=[],
            intervention=None,
            classified_at=today,
        )

    milestones = account.get("milestones", [])
    tier       = int(account.get("tier", 2))

    # ── Stall scoring ──
    stall_components = {
        "champion engagement": stall_champion(account.get("champion_engagement")),
        "milestone progress":  stall_milestones(milestones, today),
        "meeting quality":     stall_meeting_quality(
                                   account.get("meeting_quality_trend"),
                                   account.get("meeting_quality_avg_30d"),
                                   account.get("low_value_streak"),
                               ),
        "interaction gap":     stall_interaction(account.get("last_interaction"), tier, today),
        "overdue action items":stall_open_items(account.get("oldest_open_item_days")),
    }

    # ── Acceleration scoring ──
    accel_components = {
        "active champion":     accel_champion(account.get("champion_engagement")),
        "milestone velocity":  accel_milestones(milestones, today),
        "meeting quality":     accel_meeting_quality(
                                   account.get("meeting_quality_trend"),
                                   account.get("meeting_quality_avg_30d"),
                               ),
        "expansion potential": accel_expansion(account.get("expansion_potential")),
        "recent interaction":  accel_interaction(account.get("last_interaction"), today),
    }

    stall_score = sum(stall_components.values())
    accel_score = sum(accel_components.values())
    net_score   = accel_score - stall_score

    if net_score >= DIVERGENCE_THRESHOLD:
        trajectory = "accelerating"
    elif net_score <= -DIVERGENCE_THRESHOLD:
        trajectory = "stalling"
    else:
        trajectory = "neutral"

    stall_drivers = [k for k, v in stall_components.items() if v > 0]
    accel_drivers = [k for k, v in accel_components.items() if v > 0]

    return TrajectoryResult(
        account_name=account.get("account_name", "Unknown"),
        trajectory=trajectory,
        stall_score=stall_score,
        accel_score=accel_score,
        net_score=net_score,
        stall_drivers=stall_drivers,
        accel_drivers=accel_drivers,
        intervention=get_intervention(trajectory, stall_drivers),
        classified_at=today,
    )


def classify_accounts(accounts: list, today: Optional[date] = None) -> list:
    """Classify a list of accounts. Returns sorted by net_score (most stalled first)."""
    results = [classify_account(a, today) for a in accounts]
    return sorted(results, key=lambda r: r.net_score)
