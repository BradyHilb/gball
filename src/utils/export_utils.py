"""
Utility functions for exporting simulation data to files
"""
import json
from datetime import datetime
from typing import Dict, Any


def export_simulation_to_env(inputs: Dict[str, Any], results: Dict[str, Any], filepath: str) -> None:
    """
    Export simulation inputs and results to a .env style file.
    
    Args:
        inputs: Dictionary containing simulation input parameters
        results: Dictionary containing simulation results
        filepath: Path where to save the file
    """
    with open(filepath, 'w') as f:
        f.write("# GBA Underwater Acoustic Propagation Tool\n")
        f.write(f"# Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("# ===== SIMULATION INPUTS =====\n")
        for key, value in inputs.items():
            if isinstance(value, (list, dict)):
                f.write(f"{key.upper()}={json.dumps(value)}\n")
            else:
                f.write(f"{key.upper()}={value}\n")
        
        f.write("\n# ===== SIMULATION RESULTS =====\n")
        for key, value in results.items():
            if key == 'model':  # Skip the model object
                continue
            if isinstance(value, (list, dict)):
                f.write(f"RESULT_{key.upper()}={json.dumps(value)}\n")
            else:
                f.write(f"RESULT_{key.upper()}={value}\n")

