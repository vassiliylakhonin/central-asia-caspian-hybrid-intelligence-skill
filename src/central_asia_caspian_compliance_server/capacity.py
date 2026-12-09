"""Deterministic Caspian capacity estimation over caller-supplied figures.

This module owns no data. Every number enters with a caller-stated source, and
the tool only combines low/high inputs into a low/high range and names the
binding constraint. It does not infer draft from water levels, forecast
demand, judge whether inputs are current, or convert between cargo units. A
result is arithmetic on the caller's assumptions, not a finding about current
Caspian operations.
"""

from __future__ import annotations

import json
from typing import Any, ClassVar

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

HOURS_PER_DAY = 24

ESTIMATE = "estimate"
INVALID_INPUT = "invalid_input"

ARITHMETIC_ASSUMPTIONS = [
    "A complete round trip takes cycle_hours; productive departures per vessel "
    "per year are operating_days_per_year * 24 / cycle_hours.",
    "The low estimate pairs each figure's low with the opposing figure's high "
    "(low payload, high cycle time, low operating days); the high estimate "
    "pairs them in reverse. The range is input-driven, not a confidence "
    "interval, and expresses no likelihood.",
    "Fleet capacity is the sum over vessel groups; each group is assumed to "
    "be dedicated to the scenario route. Shared fleets entered in more than "
    "one group are double-counted by the caller, not by this tool.",
    "Usable throughput is the minimum of fleet capacity and every supplied "
    "interface constraint; the binding element can differ between the low "
    "and the high estimate.",
    "Demand is not modeled: the result says nothing about achievable "
    "loading, revenue, or whether cargo exists for the capacity.",
    "Inputs must use the units defined by their fields; the tool does not "
    "convert kilograms, TEU, wagons, or lane-metres to metric tonnes. An omitted "
    "or blank unit uses the field unit, not a measurement conversion.",
    "Intermediates and binding constraints are calculated before rounding "
    "reported results to one decimal place.",
]

DRAFT_ASSUMPTIONS = [
    "Permissible draft is available_depth_m minus underkeel_clearance_m; both "
    "are caller-supplied with their sources. This tool holds no Caspian "
    "sea-level, gauge, or port-depth data.",
    "The payload reduction is the draft shortfall times "
    "payload_tonnes_per_metre_draft, capped at the full payload. A real "
    "payload allowance is specialist-assessed; this linear estimate is the "
    "caller's approximation, not a hydrographic or navigation-safety finding.",
    "The low side pairs the least permissible draft (low depth, high "
    "clearance) against the highest design draft and the highest "
    "tonnes-per-metre figure; the high side pairs them in reverse.",
]


class CapacityInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Figure(CapacityInput):
    """One caller-supplied quantity as a low/high range with its source."""

    low: float = Field(strict=True, allow_inf_nan=False)
    high: float = Field(strict=True, allow_inf_nan=False)
    source: str = Field(min_length=1)
    unit: str = ""
    expected_unit: ClassVar[str]
    unit_aliases: ClassVar[frozenset[str]] = frozenset()

    @field_validator("source")
    @classmethod
    def _source_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("every figure requires a non-empty source")
        return value.strip()

    @model_validator(mode="after")
    def _range_is_ordered_and_non_negative(self) -> "Figure":
        unit = self.unit.strip().casefold()
        if unit and unit not in {self.expected_unit, *self.unit_aliases}:
            raise ValueError(
                f"expected {self.expected_unit!r} units; convert inputs before submission"
            )
        if self.low < 0:
            raise ValueError("figure low must be non-negative")
        if self.high < self.low:
            raise ValueError("figure high must be greater than or equal to low")
        return self

    def echo(self) -> dict[str, Any]:
        return {"low": self.low, "high": self.high, "unit": self.unit.strip() or self.expected_unit, "source": self.source}


class VesselCount(Figure):
    expected_unit = "vessels"
    unit_aliases = frozenset({"vessel", "count", "ships", "ship"})


class Payload(Figure):
    expected_unit = "t/departure"
    unit_aliases = frozenset({
        "t", "tonne", "tonnes", "metric tonnes", "tonnes/departure",
        "tonnes per departure", "t per departure",
    })


class CycleHours(Figure):
    expected_unit = "h"
    unit_aliases = frozenset({"hour", "hours", "hr", "hrs"})


class OperatingDays(Figure):
    expected_unit = "d/year"
    unit_aliases = frozenset({"d", "day", "days", "days/year", "days per year"})


class DepthMetres(Figure):
    expected_unit = "m"
    unit_aliases = frozenset({"metre", "metres", "meter", "meters"})


class DraftPayloadSlope(Figure):
    expected_unit = "t/m"
    unit_aliases = frozenset({"tonnes/m", "tonnes per metre", "tonnes per meter"})


class AnnualThroughput(Figure):
    expected_unit = "t/year"
    unit_aliases = frozenset({
        "t", "tonne", "tonnes", "metric tonnes", "tonnes/year",
        "tonnes per year", "t per year", "t/yr",
    })


class DraftConstraint(CapacityInput):
    """Caller-supplied water-depth and draft figures for one vessel group.

    The tool stores no level or depth data: the caller supplies the current
    depth and clearance figures and their sources for each run.
    """

    available_depth_m: DepthMetres
    underkeel_clearance_m: DepthMetres
    vessel_design_draft_m: DepthMetres
    payload_tonnes_per_metre_draft: DraftPayloadSlope


class VesselGroup(CapacityInput):
    """A dedicated group of vessels with payload and cycle-time figures."""

    name: str = Field(min_length=1)
    vessels: VesselCount
    payload_tonnes_per_departure: Payload
    cycle_hours: CycleHours
    operating_days_per_year: OperatingDays
    draft_constraint: DraftConstraint | None = None

    @model_validator(mode="after")
    def _check_group_ranges(self) -> "VesselGroup":
        if self.cycle_hours.low <= 0:
            raise ValueError(f"{self.name}: cycle_hours low must be positive")
        if self.operating_days_per_year.high > 366:
            raise ValueError(f"{self.name}: operating_days_per_year cannot exceed 366")
        if not (self.vessels.low.is_integer() and self.vessels.high.is_integer()):
            raise ValueError(f"{self.name}: vessel counts must be whole numbers")
        return self


class InterfaceConstraint(CapacityInput):
    """A port, railway, terminal or wagon allocation limiting throughput."""

    name: str = Field(min_length=1)
    tonnes_per_year: AnnualThroughput


class CapacityScenario(CapacityInput):
    """The caller's full capacity question: vessel groups plus interfaces."""

    name: str = ""
    route: str = ""
    vessel_groups: list[VesselGroup] = Field(min_length=1)
    interface_constraints: list[InterfaceConstraint] = Field(default_factory=list)


def _rounded_range(bounds: dict[str, float]) -> dict[str, float]:
    return {side: round(value, 1) for side, value in bounds.items()}


def _display_group(group: dict[str, Any]) -> dict[str, Any]:
    for key in ("departures_per_vessel_per_year", "capacity_tonnes_per_year"):
        group[key] = _rounded_range(group[key])
    if "draft" in group:
        for key in ("permissible_draft_m", "payload_reduction_tonnes",
                    "effective_payload_tonnes_per_departure"):
            group["draft"][key] = _rounded_range(group["draft"][key])
    return group


def _draft_adjustment(constraint: DraftConstraint, payload: Figure) -> dict[str, Any]:
    permissible_low = constraint.available_depth_m.low - constraint.underkeel_clearance_m.high
    permissible_high = constraint.available_depth_m.high - constraint.underkeel_clearance_m.low
    shortfall_low = max(0.0, constraint.vessel_design_draft_m.high - permissible_low)
    shortfall_high = max(0.0, constraint.vessel_design_draft_m.low - permissible_high)
    reduction_low = min(payload.low, shortfall_low * constraint.payload_tonnes_per_metre_draft.high)
    reduction_high = min(payload.high, shortfall_high * constraint.payload_tonnes_per_metre_draft.low)
    return {
        "inputs": {
            "available_depth_m": constraint.available_depth_m.echo(),
            "underkeel_clearance_m": constraint.underkeel_clearance_m.echo(),
            "vessel_design_draft_m": constraint.vessel_design_draft_m.echo(),
            "payload_tonnes_per_metre_draft": constraint.payload_tonnes_per_metre_draft.echo(),
        },
        "permissible_draft_m": {"low": permissible_low, "high": permissible_high},
        "draft_limited": {"low": shortfall_low > 0, "high": shortfall_high > 0},
        "payload_reduction_tonnes": {"low": reduction_low, "high": reduction_high},
        "effective_payload_tonnes_per_departure": {
            "low": payload.low - reduction_low,
            "high": payload.high - reduction_high,
        },
    }


def _group_capacity(group: VesselGroup) -> dict[str, Any]:
    departures_low = (
        group.operating_days_per_year.low * HOURS_PER_DAY / group.cycle_hours.high
    )
    departures_high = (
        group.operating_days_per_year.high * HOURS_PER_DAY / group.cycle_hours.low
    )
    payload_low = group.payload_tonnes_per_departure.low
    payload_high = group.payload_tonnes_per_departure.high
    draft = None
    if group.draft_constraint is not None:
        draft = _draft_adjustment(group.draft_constraint, group.payload_tonnes_per_departure)
        payload_low = draft["effective_payload_tonnes_per_departure"]["low"]
        payload_high = draft["effective_payload_tonnes_per_departure"]["high"]
    capacity_low = group.vessels.low * payload_low * departures_low
    capacity_high = group.vessels.high * payload_high * departures_high
    result = {
        "name": group.name,
        "inputs": {
            "vessels": group.vessels.echo(),
            "payload_tonnes_per_departure": group.payload_tonnes_per_departure.echo(),
            "cycle_hours": group.cycle_hours.echo(),
            "operating_days_per_year": group.operating_days_per_year.echo(),
        },
        "departures_per_vessel_per_year": {
            "low": departures_low,
            "high": departures_high,
        },
        "capacity_tonnes_per_year": {
            "low": capacity_low,
            "high": capacity_high,
        },
    }
    if draft is not None:
        result["draft"] = draft
    return result


def estimate_capacity(scenario: CapacityScenario) -> dict[str, Any]:
    """Combine caller-supplied figures into a capacity range. Adds nothing."""
    groups = [_group_capacity(group) for group in scenario.vessel_groups]
    fleet_low = sum(g["capacity_tonnes_per_year"]["low"] for g in groups)
    fleet_high = sum(g["capacity_tonnes_per_year"]["high"] for g in groups)

    candidates_low: list[tuple[str, float]] = [("fleet", fleet_low)]
    candidates_high: list[tuple[str, float]] = [("fleet", fleet_high)]
    interfaces = []
    for constraint in scenario.interface_constraints:
        interfaces.append(
            {"name": constraint.name, "tonnes_per_year": constraint.tonnes_per_year.echo()}
        )
        candidates_low.append((constraint.name, constraint.tonnes_per_year.low))
        candidates_high.append((constraint.name, constraint.tonnes_per_year.high))

    binding_low, usable_low = min(candidates_low, key=lambda item: item[1])
    binding_high, usable_high = min(candidates_high, key=lambda item: item[1])

    return {
        "status": ESTIMATE,
        "tool": "estimate_caspian_capacity",
        "result_is_not_a_finding": True,
        "human_review_required": True,
        "scenario": {"name": scenario.name, "route": scenario.route},
        "vessel_groups": [_display_group(group) for group in groups],
        "fleet_capacity_tonnes_per_year": _rounded_range({"low": fleet_low, "high": fleet_high}),
        "interface_constraints": interfaces,
        "usable_throughput_tonnes_per_year": _rounded_range(
            {"low": usable_low, "high": usable_high}
        ),
        "binding_constraint": {"low": binding_low, "high": binding_high},
        "arithmetic_assumptions": ARITHMETIC_ASSUMPTIONS
        + (DRAFT_ASSUMPTIONS if any(g.draft_constraint for g in scenario.vessel_groups) else []),
        "detail": (
            "Deterministic arithmetic over caller-supplied figures only. Every "
            "input number carries the source the caller stated; the tool adds "
            "no data and does not check whether inputs are current. This is "
            "not a finding about current Caspian operations."
        ),
    }


def estimate_capacity_json(arguments: dict[str, Any]) -> str:
    """Tool entry point: validate, estimate, and serialize. Never raises."""
    try:
        scenario = CapacityScenario.model_validate(arguments)
        # Finite inputs can still overflow intermediate float arithmetic.
        return json.dumps(estimate_capacity(scenario), allow_nan=False)
    except (ValueError, OverflowError) as exc:
        return json.dumps(
            {
                "status": INVALID_INPUT,
                "tool": "estimate_caspian_capacity",
                "detail": f"Invalid scenario: {exc}. No defaults were substituted; "
                "supply every figure with its source.",
                "result_is_not_a_finding": True,
                "human_review_required": True,
            }
        )
