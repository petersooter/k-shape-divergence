# k-shape-divergence

Early detection of whether enterprise customers are accelerating toward value or stalling toward churn.

The K-Shape problem: after contract signing, customers diverge along two distinct paths. One group moves toward more usage, more value, and champion advocacy. The other stalls on implementation, disengages, and churns. The divergence happens in the first 60 days. When you average the two groups, the signal disappears into a mediocre middle. This library finds the divergence before it becomes irreversible.

Part of the [leaf-brain](https://github.com/petersooter/leaf-brain) intelligence layer, running weekly via the `/today` and `/weekly` skills.

---

## Quickstart

```bash
git clone https://github.com/petersooter/k-shape-divergence.git
cd k-shape-divergence
pip install pyyaml
python examples/classify_accounts.py
```

Output:

```
============================================================
  K-SHAPE TRAJECTORY SCAN
============================================================
  4 accounts  |  1 stalling  |  1 accelerating

  Delta Logistics              ↓ STALLING          net:-8  (stall:9 accel:1)
    Stall drivers:  champion engagement, milestone progress, meeting quality
    Intervention:   Identify or re-engage the internal champion. Exec-to-exec if champion is lost.

  Acme Corp                    → NEUTRAL            net:-1  (stall:5 accel:4)
    Stall drivers:  meeting quality, interaction gap

  Bright Systems               ↑ ACCELERATING       net:+9  (stall:1 accel:10)
    Accel drivers:  active champion, milestone velocity, meeting quality, expansion potential

  Granite Financial            ✓ IMPLEMENTED        net:+0
============================================================
```

---

## The Framework

### Why K-Shape?

Most implementation tracking asks: "what percentage complete are they?" That question misses the trajectory. An account at 40% complete that moved from 0% in the last two weeks is accelerating. An account stuck at 40% for two months is stalling. The percentage looks identical. The outcome will not.

K-Shape divergence classifies the trajectory, not the position.

### Stall Signals

| Signal | Max Points | Source |
|--------|-----------|--------|
| Champion engagement (none/lost) | 3 | `champion_engagement` |
| Champion passive | 1 | `champion_engagement` |
| No milestones completed in 30 days | 2 | `milestones` |
| No milestones completed at all | 3 | `milestones` |
| Meeting quality trend down | 2 | `meeting_quality_trend` |
| Meeting quality avg below 5 | 2 | `meeting_quality_avg_30d` |
| Low-value meeting streak (2+) | 1 | `low_value_streak` |
| Interaction gap over threshold | 2 | `last_interaction` |
| Open items over 30 days | 1 | `oldest_open_item_days` |

### Acceleration Signals

| Signal | Max Points | Source |
|--------|-----------|--------|
| Active champion | 3 | `champion_engagement` |
| Milestone completed in last 14 days | 2 | `milestones` |
| "First use case in production" completed | 3 | `milestones` |
| "Value articulated by customer" completed | 2 | `milestones` |
| Meeting quality trend up | 2 | `meeting_quality_trend` |
| Meeting quality avg above 7 | 1 | `meeting_quality_avg_30d` |
| Expansion potential medium/high | 2 | `expansion_potential` |
| Last interaction within 7 days | 1 | `last_interaction` |

### Classification Rule

| Condition | Trajectory |
|-----------|-----------|
| Acceleration minus Stall >= 3 | `accelerating` |
| Stall minus Acceleration >= 3 | `stalling` |
| Otherwise | `neutral` |
| `implementation_status` = Implemented | `implemented` |

---

## Input Format

Accounts as Python dicts or loaded from a YAML file.

```yaml
accounts:
  - account_name: "Acme Corp"
    implementation_status: "In Progress"  # Not Started | In Progress | Stalled | Implemented
    tier: 1                                # 1 (strategic) | 2 (core) | 3 (long-tail)
    champion_engagement: passive           # active | passive | lost | none
    meeting_quality_trend: down
    meeting_quality_avg_30d: 3.8
    low_value_streak: 3
    last_interaction: "2026-04-28"
    oldest_open_item_days: 35
    expansion_potential: low
    milestones:
      - name: "API credentials issued"
        completed: "2026-01-15"
      - name: "First successful API call"
        completed: null
```

---

## Usage

### Python

```python
from kshape import classify_accounts

accounts = [...]  # list of dicts
results = classify_accounts(accounts)

for r in results:
    print(r.account_name, r.trajectory)
    print("Net score:", r.net_score)       # negative = stalling
    print("Stall drivers:", r.stall_drivers)
    print("Intervention:", r.intervention)
```

### CLI

```bash
python examples/classify_accounts.py --input my_accounts.yaml
```

### Run tests

```bash
python tests/test_classifier.py
# 6 passed, 0 failed
```

---

## Intervention Playbook

When trajectory is `stalling`, the classifier returns the highest-priority intervention based on the leading stall driver:

| Driver | Intervention |
|--------|-------------|
| Champion engagement | Identify or re-engage internal champion. Exec-to-exec if lost. |
| Milestone progress | Break next milestone into smaller steps. Remove blockers in next call. |
| Meeting quality | Restructure agenda. One high-impact topic only for next call. |
| Interaction gap | Proactive outreach. Do not wait for the customer to reach out. |
| Overdue action items | Action item audit. Close or retire items over 30 days old. |

---

## Part of leaf-brain

This classifier runs inside [leaf-brain](https://github.com/petersooter/leaf-brain) as part of the `/today` daily briefing and `/weekly` portfolio review. Results are written to the Google Sheets dashboard and surfaced as a forcing function when accounts are stalling within the first 60 days.

---

## License

MIT
