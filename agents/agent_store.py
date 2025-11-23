import json
from pathlib import Path
from datetime import datetime

from config.paths import BASE

AGENT_LOG = Path(BASE) / "logs" / "agent_decisions.jsonl"
AGENT_LOG.parent.mkdir(parents=True, exist_ok=True)


def log_decision(decision: dict):
    decision = {
        **decision,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    with AGENT_LOG.open("a") as f:
        f.write(json.dumps(decision) + "\n")


def load_recent_decisions(limit: int = 20):
    if not AGENT_LOG.exists():
        return []

    lines = AGENT_LOG.read_text().strip().splitlines()
    lines = lines[-limit:]
    decisions = []
    for line in lines:
        try:
            decisions.append(json.loads(line))
        except Exception:
            continue
    return decisions
