# src/substitutions.py
from typing import List, Dict

LOCAL_SUBS = {
    "butter": ["margarine", "olive oil"],
    "cream": ["milk", "yogurt"],
    "cheese": ["paneer", "tofu"],
    "egg": ["flax egg (1 tbsp flax + 3 tbsp water)", "applesauce (1/4 cup)"]
}

def get_substitutions(missing: List[str]) -> Dict[str, List[str]]:
    return {m: LOCAL_SUBS[m] for m in missing if m in LOCAL_SUBS}
