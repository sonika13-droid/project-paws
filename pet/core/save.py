import os
import json
from pet.core.stats import PetStats

import sys

if getattr(sys, 'frozen', False):
    DEFAULT_SAVE_PATH = os.path.join(
        os.environ.get("APPDATA", os.path.expanduser("~")),
        "ProjectPaws",
        "save.json"
    )
else:
    DEFAULT_SAVE_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
        "data", 
        "save.json"
    )

def save_pet(stats: PetStats, filepath=DEFAULT_SAVE_PATH):
    """Save PetStats to a JSON file."""
    try:
        dir_name = os.path.dirname(filepath)
        if not os.path.exists(dir_name):
            os.makedirs(dir_name, exist_ok=True)
            
        data = stats.to_dict()
        with open(filepath, "w") as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving pet data: {e}")
        return False

def load_pet(filepath=DEFAULT_SAVE_PATH) -> PetStats:
    """Load PetStats from a JSON file. Returns a new PetStats instance if load fails."""
    stats = PetStats()
    if os.path.exists(filepath):
        try:
            with open(filepath, "r") as f:
                data = json.load(f)
            stats.from_dict(data)
        except Exception as e:
            print(f"Error loading pet data (using default stats): {e}")
    else:
        # Save default file
        save_pet(stats, filepath)
    return stats
