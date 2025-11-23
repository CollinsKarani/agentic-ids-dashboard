#!/usr/bin/env python3
import importlib
import traceback

MODULES_TO_TEST = [
    # --- MAIN APP ---
    "main",

    # --- CONFIG MODULES ---
    "config.paths",
    "config.constants",
    "config.agent_config",

    # --- UTILS ---
    "utils.data_loader",
    "utils.helpers",
    "utils.llm_client",

    # --- AGENTS ---
    "agents.assistant",
    "agents.agent_engine",
    "agents.agent_store",
    "agents.world_model",

    # --- COMPONENT GROUPS ---
    "components.nav",

    "components.overview.render",
    "components.detections.render",
    "components.maps.render",
    "components.threat_intel.render",
    "components.hunt.render",
    "components.agent_panel.render",
    "components.chat.render",
]


def test_import(module_name):
    print(f"🔎 Testing import: {module_name} .")
    try:
        importlib.import_module(module_name)
        print(f"   ✅ SUCCESS: {module_name}\n")
    except Exception:
        print(f"   ❌ FAILED: {module_name}")
        print("   --- TRACEBACK ---")
        traceback.print_exc()
        print("--------------------\n")


if __name__ == "__main__":
    print("\n====== FUSION IDS IMPORT CHECK ======\n")

    for module in MODULES_TO_TEST:
        test_import(module)

    print("\n====== CHECK COMPLETE ======\n")
