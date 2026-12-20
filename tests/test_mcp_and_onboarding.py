"""Tests for the zero-dependency stdio MCP server, CLI onboarding/--json, devcontainer, notebook, and benchmarks."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from typer.testing import CliRunner

from conjecture_lab.cli import app
from conjecture_lab.config import load_config
from conjecture_lab.mcp_server import MCP_PROTOCOL_VERSION, TOOL_DEFINITIONS, handle_message

runner = CliRunner()
REPO_ROOT = Path(__file__).resolve().parents[1]


def test_mcp_protocol_handshake_and_errors():
    init = handle_message(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": MCP_PROTOCOL_VERSION, "capabilities": {}, "clientInfo": {"name": "pytest"}},
        }
    )
    assert init is not None
    assert init["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    assert init["result"]["serverInfo"]["name"] == "conjecture-lab"

    # Notification produces no response
    assert handle_message({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None

    ping = handle_message({"jsonrpc": "2.0", "id": 2, "method": "ping"})
    assert ping == {"jsonrpc": "2.0", "id": 2, "result": {}}

    listed = handle_message({"jsonrpc": "2.0", "id": 3, "method": "tools/list"})
    assert listed is not None
    names = [t["name"] for t in listed["result"]["tools"]]
    assert len(names) == 7
    assert names == [
        "get_network_status",
        "list_open_tasks",
        "get_conjecture",
        "get_opportunity_map",
        "search_resonance",
        "run_offline_audit",
        "analyze_signal",
    ]

    bad_method = handle_message({"jsonrpc": "2.0", "id": 4, "method": "nonexistent/method"})
    assert bad_method is not None and bad_method["error"]["code"] == -32601

    bad_tool = handle_message({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "nope", "arguments": {}}})
    assert bad_tool is not None and bad_tool["error"]["code"] == -32602


def _call_mcp(name: str, arguments: dict | None = None) -> dict:
    cfg = load_config()
    resp = handle_message(
        {
            "jsonrpc": "2.0",
            "id": 99,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments or {}},
        },
        cfg=cfg,
    )
    assert resp is not None
    assert resp["result"]["isError"] is False, resp["result"]
    return json.loads(resp["result"]["content"][0]["text"])


def test_mcp_all_seven_tools_in_process():
    status = _call_mcp("get_network_status")
    assert status["stats"]["total_tasks"] == 1620
    assert status["stats"]["total_receipts"] >= 6
    assert status["ready_cpu_t3_count"] > 0

    tasks = _call_mcp("list_open_tasks", {"hardware": "cpu", "task_type": "T3_dnds_phylo", "limit": 5, "ready_only": True})
    assert tasks["count"] == 5
    for t in tasks["tasks"]:
        assert t["hardware"] == "cpu"
        assert t["bioproject_count"] >= 2
        assert "conjecture-lab net run --task " in t["commands"]["run"]

    conj = _call_mcp("get_conjecture", {"conjecture_id": 138})
    assert conj["conjecture"]["id"] == "138"
    assert conj["opportunity"]["bioproject_count"] >= 20
    assert len(conj["linked_tasks"]) == 6

    opp = _call_mcp("get_opportunity_map", {"status": "unclaimed", "limit": 5})
    assert opp["count"] == 5
    assert opp["stats"]["unclaimed"] >= 200

    res = _call_mcp("search_resonance", {"blind_spots_only": True, "cross_section_only": True, "limit": 5})
    assert res["matched_edge_count"] >= 50
    for e in res["edges"]:
        assert e["blind_spot"] is True
        assert e["cross_section"] is True

    meta = _call_mcp("search_resonance", {"meta_id": "META-06", "limit": 10})
    m6 = [mc for mc in meta["meta_conjectures"] if mc["meta_id"] == "META-06"]
    assert m6, "META-06 missing from search_resonance"
    assert m6[0]["member_ids"] == ["230", "288", "284", "58", "150"]

    audit = _call_mcp("run_offline_audit", {"sample": "fridge"})
    assert audit["mode"] == "offline_heuristic"
    assert audit["bayesian"] is not None
    assert len(audit["gates"]) == 6
    assert audit["next_best_action"] is not None

    alien = _call_mcp("analyze_signal", {"sample": "alien_8bp"})
    assert alien["fft"]["period_snr"]["8"] > 50.0
    assert alien["fft"]["snr_3bp"] < 5.0
    assert any("non_triplet_period_peak" in f for f in alien["flags"])

    phage = _call_mcp("analyze_signal", {"sample": "phage"})
    assert phage["fft"]["period_snr"]["8"] < 10.0
    assert phage["flags"] == []


def test_mcp_stdio_subprocess_newline_and_content_length():
    # 1. Newline-delimited JSON-RPC 2.0 (default MCP 2024-11-05)
    req_lines = "\n".join(
        [
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": MCP_PROTOCOL_VERSION}}),
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "analyze_signal", "arguments": {"sample": "alien_8bp"}}}),
        ]
    ) + "\n"
    proc = subprocess.run(
        [sys.executable, "-m", "conjecture_lab.cli", "mcp"],
        input=req_lines.encode("utf-8"),
        capture_output=True,
        cwd=str(REPO_ROOT),
        timeout=20,
        check=True,
    )
    out_lines = [ln for ln in proc.stdout.decode("utf-8").splitlines() if ln.strip()]
    assert len(out_lines) == 3
    init_r, list_r, call_r = (json.loads(ln) for ln in out_lines)
    assert init_r["id"] == 1
    assert len(list_r["result"]["tools"]) == len(TOOL_DEFINITIONS) == 7
    assert call_r["result"]["isError"] is False
    parsed_sig = json.loads(call_r["result"]["content"][0]["text"])
    assert parsed_sig["fft"]["period_snr"]["8"] > 50.0

    # 2. Content-Length framed message resilience
    body = json.dumps({"jsonrpc": "2.0", "id": 7, "method": "ping"}).encode("utf-8")
    framed = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body
    proc2 = subprocess.run(
        [sys.executable, "-m", "conjecture_lab.cli", "mcp"],
        input=framed,
        capture_output=True,
        cwd=str(REPO_ROOT),
        timeout=20,
        check=True,
    )
    raw = proc2.stdout.decode("utf-8")
    assert raw.startswith("Content-Length: ")
    payload = json.loads(raw.split("\r\n\r\n", 1)[1])
    assert payload == {"jsonrpc": "2.0", "id": 7, "result": {}}


def test_cli_onboarding_and_json_flags():
    r_tools = runner.invoke(app, ["mcp", "--list-tools"])
    assert r_tools.exit_code == 0, r_tools.output
    data_tools = json.loads(r_tools.output)
    assert data_tools["tool_count"] == 7

    r_qs = runner.invoke(app, ["quickstart", "--json"])
    assert r_qs.exit_code == 0, r_qs.output
    data_qs = json.loads(r_qs.output)
    assert data_qs["readiness"]["total_tasks"] == 1620
    assert len(data_qs["recommended_cpu_tasks"]) == 3
    assert "mcpServers" in data_qs["mcp_config"]

    r_ns = runner.invoke(app, ["net", "status", "--json"])
    assert r_ns.exit_code == 0, r_ns.output
    data_ns = json.loads(r_ns.output)
    assert data_ns["stats"]["total_tasks"] == 1620
    assert "cpu" in data_ns["open_by_hardware"]

    r_next = runner.invoke(app, ["net", "next", "--hardware", "cpu", "--type", "T3_dnds_phylo", "--ready-only", "--limit", "3", "--json"])
    assert r_next.exit_code == 0, r_next.output
    data_next = json.loads(r_next.output)
    assert data_next["ready_only"] is True
    assert data_next["count"] == 3

    r_opp = runner.invoke(app, ["catalog", "opportunities", "--status", "UNCLAIMED", "--limit", "3", "--json"])
    assert r_opp.exit_code == 0, r_opp.output
    data_opp = json.loads(r_opp.output)
    assert len(data_opp["entries"]) == 3
    assert data_opp["stats"]["cached"] == 270

    canon_path = REPO_ROOT / "data" / "runs" / "resonance" / "resonance.json"
    had_canon = canon_path.exists()
    r_res = runner.invoke(app, ["resonance", "--blind-only", "--json"])
    assert r_res.exit_code == 0, r_res.output
    data_res = json.loads(r_res.output)
    assert data_res["stats"]["n_nodes"] == 270
    assert data_res["stats"]["n_edges_kept"] == 220
    assert len(data_res["edges"]) >= 100
    assert all(e["blind_spot"] for e in data_res["edges"])
    # Filtered CLI call must NOT overwrite or create canonical live resonance.json cache
    if had_canon:
        canon = json.loads(canon_path.read_text(encoding="utf-8"))
        assert canon["stats"]["n_edges_kept"] == 220
        assert canon["stats"]["n_cross_section_edges"] == 157
        assert canon["stats"]["n_blind_spot_edges"] == 120
    else:
        assert not canon_path.exists()


def test_onboarding_assets_and_benchmarks_valid_json():
    devc = json.loads((REPO_ROOT / ".devcontainer" / "devcontainer.json").read_text(encoding="utf-8"))
    assert "postCreateCommand" in devc
    assert "conjecture-lab doctor" in devc["postCreateCommand"]

    nb = json.loads((REPO_ROOT / "notebooks" / "conjecture_lab_quickstart.ipynb").read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert len(code_cells) == 5

    res_path = REPO_ROOT / "benchmarks" / "results.json"
    assert res_path.exists()
    bench = json.loads(res_path.read_text(encoding="utf-8"))
    assert bench["voss_fft_signal"]["contrast"]["alien_vs_phage_8bp_snr_ratio"] > 20.0
    assert bench["retro_backbone_decoy"]["decoy_generator"]["max_ca_trace_error_A"] == 0.0
    assert bench["resonance_graph"]["n_nodes"] == 270
    assert len(bench["mcp_tool_latency"]) == 7

    assert (REPO_ROOT / "benchmarks" / "README.md").exists()
    assert (REPO_ROOT / "benchmarks" / "run_benchmarks.py").exists()
