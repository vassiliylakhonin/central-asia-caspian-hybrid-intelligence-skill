"""MCP server for the Central Asia and Caspian skill.

The three screening tools are declared so the transport and tool surface can
be exercised, and each one refuses instead of answering. Four tools are
implemented, all deterministic and data-free: `estimate_caspian_capacity`
combines caller-supplied figures, each with a caller-stated source;
`draft_field_dd_checklist` returns a template of requests for local counsel;
`audit_trade_packet` cross-checks caller-supplied trade-document fields; and
`audit_departure_delay` compares two supplied departure timestamps. These tools
add no source data and make no independent real-world determination.

The first version of this file returned `{"status": "clear", "confidence": 0.95}`
for any entity name it was given, and AGENTS.md points an agent at this file to
"expose tools to the agent". A fabricated clearance is worse than no tool: an
agent has no way to tell it apart from a real screening result. Until a tool is
backed by an actual source, it must say so.
"""

from mcp.server.mcpserver import MCPServer

from .capacity import estimate_capacity_json
from .contract import unimplemented_response
from .dd_checklist import draft_field_dd_checklist_json
from .departure_delay import audit_departure_delay_json
from .trade_packet import audit_trade_packet_json

mcp = MCPServer("central-asia-caspian-compliance-server", version="0.3.0")


def _unimplemented(tool: str, needs: str, **echo: object) -> str:
    return unimplemented_response(tool, needs, **echo)


@mcp.tool()
def query_regional_sanctions(entity_name: str) -> str:
    """Screen an entity against regional sanctions lists. Not yet implemented.

    Returns status ``not_implemented``. Do not read the response as a clearance.
    """
    return _unimplemented(
        "query_regional_sanctions",
        "a sanctions list source (OFAC SDN, EU consolidated, UK OFSI, or UN)",
        entity=entity_name,
    )


@mcp.tool()
def analyze_graph_relationships(node_id: str, depth: int = 2) -> str:
    """Traverse the regional knowledge graph. Not yet implemented.

    Returns status ``not_implemented``. An empty edge list is not evidence of
    an absence of connections.
    """
    return _unimplemented(
        "analyze_graph_relationships",
        "an ownership or control graph to traverse",
        node=node_id,
        depth=depth,
    )


@mcp.tool()
def estimate_caspian_capacity(scenario: dict) -> str:
    """Estimate Caspian route capacity from caller-supplied figures.

    ``scenario`` is a JSON object: ``vessel_groups`` (name, vessels,
    payload_tonnes_per_departure, cycle_hours, operating_days_per_year, and
    an optional ``draft_constraint`` of caller-supplied depth/clearance/design
    draft figures) and optional ``interface_constraints`` (name,
    tonnes_per_year). Every figure is ``{"low": ..., "high": ..., "source":
    ...}``; a figure without a source is rejected, never defaulted. Unit is
    optional only when the value already uses the expected field unit.
    Incompatible units, non-finite values and unknown fields are rejected.
    The tool holds no sea-level or port-depth data. Returns a low/high capacity range,
    the binding constraint, and the arithmetic assumptions. The result is
    arithmetic on the caller's inputs, not a finding about current operations.
    """
    return estimate_capacity_json(scenario)


@mcp.tool()
def draft_field_dd_checklist(country: str, counterparty_type: str = "company") -> str:
    """List documents to request and questions for local counsel.

    For use when open-source data is insufficient. Returns a generic template
    marked item-by-item for verification with local counsel; document and
    registry names vary by jurisdiction. This is not screening and produces
    no finding about the counterparty.
    """
    return draft_field_dd_checklist_json(country, counterparty_type)


@mcp.tool()
def audit_trade_packet(packet: dict) -> str:
    """Cross-check caller-supplied trade-document fields for consistency.

    ``packet`` is a JSON object: ``documents`` (at least two; each with a
    ``type`` of contract/invoice/bill_of_lading/certificate_of_origin/
    insurance/other, optional ``hs_codes``, a ``date`` in YYYY-MM-DD, an
    ``amount`` as a plain number string with dot decimals (normalize locale-specific
    or ambiguous separators first), a three-letter ``currency``, and
    ``seller`` / ``buyer`` names), an optional ``incoterm`` rule, and
    optional ``freight_paid_by`` / ``insurance_paid_by`` (seller or buyer).
    Checks HS-code set agreement across documents, amount and currency
    agreement, date ordering, named-party agreement after normalization, and
    whether the supplied payers match the Incoterm allocation (ICC Incoterms
    2020 definitions). Each critical field gets its own verdict and the
    aggregate is worst-of: one failed field fails the packet, and a field
    with too little data to compare is marked ``needs_human_review``.
    Optional quote_review compares two supplied offers for the same shipment,
    origin, currency and final destination on as_of. Supply source_id, endpoint,
    valid_from, valid_until, base and extras for each offer, along with those
    same scope fields. Unknown extras require review. Only a complete pair with
    passing documents gets totals. Optional required_charge_items selects
    charge categories; each quote then needs charge_coverage entries. Included
    charges need an evidence_ref; not_applicable needs a rationale. Missing,
    excluded or unpriced required items block ranking, even if extras is zero.
    Coverage and evidence references are caller assertions, not verified.
    Totals are not all-in prices. No market pricing or external lookup.
    A flag means the supplied fields disagree; a pass is not a clearance.
    """
    return audit_trade_packet_json(packet)


@mcp.tool()
def audit_departure_delay(packet: dict) -> str:
    """Compare the confirmed and actual departure of one shipment on one leg.

    Each of baseline and actual requires source_ref, shipment_id, leg_id,
    event ("departure"), status ("confirmed" and "actual", respectively), and
    timestamp (YYYY-MM-DDTHH:MM:SS with Z or a numeric UTC offset). Optional
    operator_notice requires source_ref, shipment_id, leg_id, event and cause;
    optional weather_context requires source_ref and summary. Weather does not
    establish a cause. Even a matching notice is attributed to the operator.
    This is arithmetic on caller-supplied records, not authentication,
    a liability decision or a force majeure determination.
    """
    return audit_departure_delay_json(packet)


@mcp.tool()
def retrieve_memory_context(client_id: str) -> str:
    """Retrieve a client's recorded risk appetite and past verdicts. Not yet implemented.

    Returns status ``not_implemented``. Absence of escalations here does not mean
    a client has none.
    """
    return _unimplemented(
        "retrieve_memory_context",
        "a persisted client record store",
        client=client_id,
    )


def main() -> None:
    """Console-script entry point declared in ``pyproject.toml``."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
