"""Compare two caller-supplied departure records without making a legal finding."""

import json
import re
from datetime import datetime, timezone
from typing import Any

_TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:Z|[+-](?:0[0-9]|1[0-4]):[0-5][0-9])"
)
_SCOPE = ("shipment_id", "leg_id", "event")
_RECORD = (*_SCOPE, "source_ref", "status", "timestamp")
_NOTICE = (*_SCOPE, "source_ref", "cause")
_WEATHER = ("source_ref", "summary")
_LIMIT = "Caller-supplied records only; no authentication, liability or force majeure determination."


def _shape(value: Any, required: tuple[str, ...]) -> bool:
    return isinstance(value, dict) and set(value) == set(required) and all(
        isinstance(value[key], str) and value[key] and value[key].strip() == value[key]
        for key in required
    )


def _timestamp(value: str) -> datetime | None:
    if not _TIMESTAMP.fullmatch(value) or value.endswith("-00:00"):
        return None
    if value[-6:-3] in {"+14", "-14"} and not value.endswith(":00"):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (OverflowError, ValueError):
        return None


def _same_scope(first: dict, second: dict) -> bool:
    return all(first[key] == second[key] for key in _SCOPE)


def audit_departure_delay(packet: dict) -> dict:
    """Return a signed departure offset only from comparable records."""
    evidence: dict[str, dict] = {}
    result = {
        "status": "needs_human_review",
        "offset_seconds": None,
        "cause_status": "not_assessed",
        "operator_cause": None,
        "evidence": evidence,
        "reasons": [],
        "limitation": _LIMIT,
    }
    reasons = result["reasons"]
    if not isinstance(packet, dict) or set(packet) - {
        "baseline", "actual", "operator_notice", "weather_context",
    }:
        reasons.append("invalid_packet")
        return result
    times = {}
    for name, expected_status in (("baseline", "confirmed"), ("actual", "actual")):
        record = packet.get(name)
        if not _shape(record, _RECORD):
            reasons.append(f"{name}_missing_or_invalid")
            continue
        evidence[name] = dict(record)
        if record["status"] != expected_status:
            reasons.append(f"{name}_status_not_{expected_status}")
        if record["event"] != "departure":
            reasons.append(f"{name}_event_not_departure")
        instant = _timestamp(record["timestamp"])
        if instant is None:
            reasons.append(f"{name}_timestamp_invalid_or_missing_offset")
        else:
            times[name] = instant
            evidence[name]["timestamp_utc"] = instant.isoformat().replace("+00:00", "Z")
    if "baseline" in evidence and "actual" in evidence and not _same_scope(
        evidence["baseline"], evidence["actual"],
    ):
        reasons.append("shipment_leg_or_event_mismatch")
    weather = packet.get("weather_context")
    if _shape(weather, _WEATHER):
        evidence["weather_context"] = dict(weather)
    blocked = bool(reasons)
    if weather is not None and "weather_context" not in evidence:
        reasons.append("invalid_weather_context_ignored")
    if blocked:
        return result
    seconds = int((times["actual"] - times["baseline"]).total_seconds())
    result["offset_seconds"] = seconds
    result["status"] = "delayed" if seconds > 0 else "not_delayed"
    if seconds <= 0:
        return result
    result["cause_status"] = "unconfirmed"
    notice = packet.get("operator_notice")
    if _shape(notice, _NOTICE) and _same_scope(notice, evidence["baseline"]):
        evidence["operator_notice"] = dict(notice)
        result["cause_status"] = "operator_attributed"
        result["operator_cause"] = notice["cause"]
    else:
        reasons.append(
            "operator_notice_missing" if notice is None else "operator_notice_invalid_or_out_of_scope"
        )
    return result


def audit_departure_delay_json(packet: dict) -> str:
    return json.dumps(audit_departure_delay(packet), ensure_ascii=False)
