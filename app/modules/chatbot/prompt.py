from pathlib import Path

CHEMIN = Path(__file__).parent / "prompt_systeme.txt"


def charger_prompt_systeme() -> str:
    return CHEMIN.read_text(encoding="utf-8")