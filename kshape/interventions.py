"""Intervention recommendations based on trajectory and stall drivers."""

from typing import List, Optional


STALL_INTERVENTIONS = {
    "champion engagement": "Identify or re-engage the internal champion. Exec-to-exec if champion is lost.",
    "milestone progress":  "Break the next milestone into smaller steps. Remove blockers in next call.",
    "meeting quality":     "Restructure agenda. Focus the next call on one high-impact topic only.",
    "interaction gap":     "Proactive outreach required. Do not wait for the customer to reach out.",
    "overdue action items":"Action item audit. Close or retire items over 30 days old.",
}

TRAJECTORY_MESSAGES = {
    "stalling":     "Account is on the downward K-arm. Intervention required before divergence is irreversible.",
    "neutral":      "Account is neither accelerating nor stalling. Monitor weekly.",
    "accelerating": "Account is on the upward K-arm. Reinforce momentum, explore expansion.",
    "implemented":  "Implementation complete. Shift focus to value realization and QBR cadence.",
}


def get_intervention(trajectory: str, stall_drivers: List[str]) -> Optional[str]:
    """Return the highest-priority intervention recommendation."""
    if trajectory != "stalling":
        return TRAJECTORY_MESSAGES.get(trajectory)
    if not stall_drivers:
        return TRAJECTORY_MESSAGES["stalling"]
    # Return intervention for the first (highest-priority) driver
    return STALL_INTERVENTIONS.get(stall_drivers[0], TRAJECTORY_MESSAGES["stalling"])
