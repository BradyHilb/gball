"""
Utility functions for saving and loading scenario configuration files.
"""
import json
from datetime import datetime
from typing import Dict, Any

SCENARIO_CONFIG_VERSION = "1.0"


def build_scenario_config(scenario: Dict[str, Any],
                          vessel: Dict[str, Any],
                          environment: Dict[str, Any],
                          simulation: Dict[str, Any]) -> Dict[str, Any]:
    """Assemble scenario configuration dictionary."""
    return {
        "version": SCENARIO_CONFIG_VERSION,
        "metadata": {
            "export_date": datetime.now().isoformat()
        },
        "scenario": scenario,
        "vessel": vessel,
        "environment": environment,
        "simulation": simulation
    }


def save_scenario_config(filepath: str, config: Dict[str, Any]) -> None:
    """Save scenario configuration to JSON file."""
    with open(filepath, "w") as f:
        json.dump(config, f, indent=4)


def load_scenario_config(filepath: str) -> Dict[str, Any]:
    """Load scenario configuration from JSON file."""
    with open(filepath, "r") as f:
        data = json.load(f)
    return data

