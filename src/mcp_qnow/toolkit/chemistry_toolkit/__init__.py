import re

from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok

ATOMIC_MASSES = {
    "H": 1.008,
    "C": 12.011,
    "N": 14.007,
    "O": 15.999,
    "S": 32.06,
    "P": 30.974,
    "F": 18.998,
    "Cl": 35.45,
}


def _parse_formula(formula: str) -> dict[str, int]:
    tokens = re.findall(r"([A-Z][a-z]?)(\d*)", formula)
    if not tokens:
        raise ValueError(f"Invalid formula: {formula}")
    counts: dict[str, int] = {}
    for element, count in tokens:
        counts[element] = counts.get(element, 0) + (int(count) if count else 1)
    return counts


def molecular_weight(formula: str) -> str:
    try:
        counts = _parse_formula(formula)
        unknown = [element for element in counts if element not in ATOMIC_MASSES]
        if unknown:
            return err(f"Unsupported elements: {', '.join(unknown)}")
        weight = sum(ATOMIC_MASSES[element] * count for element, count in counts.items())
        return ok({"formula": formula, "composition": counts, "molecular_weight": round(weight, 4)})
    except Exception as exc:
        return err(str(exc))


def count_atoms(formula: str) -> str:
    try:
        counts = _parse_formula(formula)
        return ok({"formula": formula, "atom_counts": counts, "total_atoms": sum(counts.values())})
    except Exception as exc:
        return err(str(exc))


def validate_formula(formula: str) -> str:
    try:
        counts = _parse_formula(formula)
        return ok({"formula": formula, "valid": True, "composition": counts})
    except Exception as exc:
        return err(str(exc))
