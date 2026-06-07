import json

from mcp_qnow.toolkit import chemistry_toolkit


def _payload(raw: str) -> dict:
    return json.loads(raw)


def test_molecular_weight_water():
    result = _payload(chemistry_toolkit.molecular_weight("H2O"))
    assert result["ok"] is True
    assert result["data"]["molecular_weight"] == 18.015


def test_count_atoms():
    result = _payload(chemistry_toolkit.count_atoms("CO2"))
    assert result["data"]["atom_counts"] == {"C": 1, "O": 2}


def test_validate_formula():
    result = _payload(chemistry_toolkit.validate_formula("NaCl"))
    assert result["ok"] is True
