from typing import Dict, Any
from datetime import datetime

from .world_model import build_world_state
from .agent_store import log_decision
from config.agent_config import AGENT_CONFIG
from config.paths import BASE
from config.constants import mitre_mapping


def run_reasoning_cycle(df) -> Dict[str, Any]:
    """
    Very simple agentic loop (sandbox mode).
    Reads world state, proposes one safe action, logs it.
    """
    world = build_world_state(df)

    # Naive heuristic: if a single attack dominates, suggest lowering threshold slightly
    dominant_attack = world.get("top_attack")
    distribution = world.get("attack_distribution", {})
    suggested_action = "noop"
    reason = "No clear dominant pattern detected."

    if distribution and dominant_attack:
        total = sum(distribution.values())
        share = distribution[dominant_attack] / total if total > 0 else 0
        if share > 0.6:
            suggested_action = "adjust_threshold_down"
            reason = (
                f"{dominant_attack} represents {share*100:.1f}% of alerts; "
                "suggest lowering detection threshold slightly for better sensitivity."
            )

    decision = {
        "time": datetime.utcnow().isoformat() + "Z",
        "world_state": world,
        "suggested_action": suggested_action,
        "sandbox": AGENT_CONFIG["sandbox_mode"],
        "reason": reason,
    }

    log_decision(decision)
    return decision
