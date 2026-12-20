"""Project one EU02 mass field pair; verify lineage only from operator evidence."""
import re
from fractions import Fraction

from reconcile import reconcile, valid_id

_TO_KG = {"GRM": Fraction(1, 1000), "KGM": Fraction(1), "TNE": Fraction(1000)}
_MASS = re.compile(r"[0-9]{1,16}(?:\.[0-9]{1,6})?")
_PADDED_MASS = re.compile(r"([0-9]{1,16}\.[0-9]{6})0+")


def verify_eu02(source, consolidated, export, operator_links=None):
    """Inputs are normalized synthetic snapshots, not validated EU02/eCMR payloads.

    operator_links must be a separate receiver-side package crosswalk for the
    same movement as the EU02 mass export, not a copy of the sender's links.
    """
    result = {
        "scope": "eu02_gross_mass_and_operator_lineage_demo",
        "efti_schema_validation_performed": False,
        "mass": "review",
        "package_lineage": "not_verified",
        "findings": [],
    }

    def flag(code):
        result["findings"].append({"code": code})

    baseline = reconcile({"source": source, "consolidated_ecmr": consolidated,
                          "efti_candidate": consolidated})
    for entry in baseline["findings"]:
        result["findings"].append(entry)
    if (not isinstance(export, dict)
            or set(export) != {"eFTI41", "eFTI42", "movement_ref"}
            or not valid_id(export["movement_ref"])):
        flag("eu02.projection_invalid")
        return result
    value, unit = export["eFTI41"], export["eFTI42"]
    if isinstance(value, str):
        # Some exporters pad the decimal with zeros. Never round extra precision.
        padded = _PADDED_MASS.fullmatch(value)
        if padded:
            value = padded.group(1)
    if (not isinstance(value, str) or not _MASS.fullmatch(value)
            or not isinstance(unit, str) or unit not in _TO_KG):
        flag("eu02.mass_or_unit_invalid")
    elif "consolidated_ecmr" not in baseline["totals"]:
        flag("ecmr.mass_not_verified")
    elif Fraction(value) * _TO_KG[unit] != baseline["totals"]["consolidated_ecmr"]["gross_mass_kg"]:
        flag("eu02.gross_mass_changed")
    else:
        result["mass"] = "match_in_scope"

    if operator_links is None:
        return result
    if (not isinstance(operator_links, dict)
            or set(operator_links) != {"movement_ref", "packages"}
            or operator_links["movement_ref"] != export["movement_ref"]):
        flag("operator.movement_not_matched")
        return result
    checked = reconcile({"source": source, "consolidated_ecmr": consolidated,
                         "efti_candidate": operator_links["packages"]})
    result["package_lineage"] = checked["status"]
    for finding in checked["findings"]:
        item = dict(finding)
        if "transition" in item:
            item["transition"] = item["transition"].replace("efti_candidate", "operator_export")
        if item.get("stage") == "efti_candidate":
            item["stage"] = "operator_export"
        if item not in result["findings"]:
            result["findings"].append(item)
    return result
