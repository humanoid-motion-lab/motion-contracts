import json
from pathlib import Path

import pytest
from jsonschema import ValidationError

from motion_contracts.validation import SCHEMAS, validate, validate_pair, validator

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.fixture
def manifest():
    return json.loads((EXAMPLES / "synthetic_manifest.json").read_text())


@pytest.fixture
def graph():
    return json.loads((EXAMPLES / "synthetic_graph.json").read_text())


@pytest.mark.parametrize("schema_path", sorted(SCHEMAS.glob("*.schema.json")))
def test_schema_definition(schema_path):
    validator(schema_path.name.removesuffix(".schema.json"))


def test_synthetic_manifest_is_valid(manifest):
    validate("manifest", manifest)
    assert manifest["data_category"] == "SYNTHETIC_FIXTURE"


@pytest.mark.parametrize(
    "changes",
    [
        {"data_category": "REAL_G1_FAILURE", "outcome": "FAILURE"},
        {"data_category": "SIM_SUCCESS", "provenance": "robot_measured"},
        {"outcome": "FAILURE"},
        {"start_s": 2},
    ],
)
def test_rejects_inconsistent_manifest(manifest, changes):
    with pytest.raises(ValidationError):
        validate("manifest", manifest | changes)


def test_pair_requires_matching_verified_counterparts(manifest):
    # In-memory synthetic records exercise schema branches for log categories.
    common = manifest | {
        "access_status": "VERIFIED_LOG",
        "outcome_evidence": "Fixture assertion",
        "license": "Fixture license",
        "data_uri": "fixture://counterpart",
        "sha256": "a" * 64,
        "robot_model": "Unitree G1",
        "robot_configuration_id": "fixture-robot",
        "policy_id": "fixture-policy",
        "command_id": "fixture-command",
        "initial_condition_id": "fixture-initial",
        "pair_id": "fixture-pair",
    }
    sim = common | {
        "provenance": "simulated",
        "outcome": "SUCCESS",
        "data_category": "SIM_SUCCESS",
    }
    real = common | {
        "provenance": "robot_measured",
        "outcome": "FAILURE",
        "episode_id": "fixture-02",
        "data_category": "REAL_G1_FAILURE",
        "sha256": "b" * 64,
    }
    keys = ("dataset_id", "episode_id", "segment_id")
    pair = {
        "schema_version": "0.1.0",
        "pair_id": "fixture-pair",
        "data_category": "SIM_SUCCESS_REAL_FAILURE_PAIR",
        "simulation": {key: sim[key] for key in keys},
        "real": {key: real[key] for key in keys},
        "evidence": dict.fromkeys(
            (
                "policy",
                "command",
                "action",
                "initial_conditions",
                "robot_configuration",
                "corresponding_execution",
            ),
            "SYNTHETIC_FIXTURE",
        ),
    }
    validate_pair(pair, sim, real)
    with pytest.raises(ValidationError, match="policy_id"):
        validate_pair(pair, sim, real | {"policy_id": "different"})
    with pytest.raises(ValidationError, match="counterpart"):
        validate_pair(pair, sim, real | {"access_status": "UNVERIFIED"})


def test_draft_parameters_are_unset():
    profile = json.loads((EXAMPLES / "joint_graph.draft.json").read_text())
    validate("joint-graph-config", profile)
    assert profile["sampling_period_s"] is None
    assert profile["edge_threshold"] is None
    with pytest.raises(ValidationError):
        validate("joint-graph-config", profile | {"status": "APPROVED"})


def test_missing_joint_sample():
    sample = {
        "episode_id": "fixture",
        "timestamp_s": 0,
        "joint_id": "fixture-joint",
        "position_rad": None,
        "velocity_rad_s": None,
        "target_rad": None,
        "torque_nm": None,
        "validity": "MISSING",
    }
    validate("joint-sample", sample)
    with pytest.raises(ValidationError):
        validate("joint-sample", sample | {"timestamp_s": -1})


def test_synthetic_graph(graph):
    validate("joint-graph", graph)
    assert graph["data_category"] == "SYNTHETIC_FIXTURE"


def test_action_id_format():
    action = json.loads((EXAMPLES / "action-entry.json").read_text())
    validate("action-entry", action)
    with pytest.raises(ValidationError):
        validate("action-entry", action | {"action_id": "Fixture Motion"})


def test_joint_order_must_match():
    mapping = json.loads((EXAMPLES / "g1-joint-map.json").read_text())
    validate("g1-joint-map", mapping)
    with pytest.raises(ValidationError, match="joint order"):
        validate("g1-joint-map", mapping | {"joint_ids_in_order": ["other_joint"]})


def test_team_run_is_compatible_with_legacy_records():
    checksum = "0" * 64
    run = {
        "schema_version": "0.1.0",
        "analysis_id": "A01",
        "run_id": "fixture-run",
        "executed_at": "2026-01-01T00:00:00Z",
        "git_commit_sha": None,
        "data_category": "SYNTHETIC_FIXTURE",
        "inputs": [{"source": "fixture", "version": "fixture", "sha256": checksum}],
        "config": {"path": "fixture.json", "sha256": checksum},
        "command": ["pytest"],
        "environment": {"python": "3.12", "platform": "linux", "dependencies": None},
        "results": {"status": "PASS", "summary": "fixture only"},
        "generated_files": [],
        "tests": [{"name": "schema", "status": "PASS", "evidence": "synthetic"}],
        "limitations": ["SYNTHETIC_FIXTURE"],
        "next_stage_ready": False,
    }
    validate("run", run)
    validate("team-run", run)
    validate("team-run", run | {"analysis_id": "H01"})
    with pytest.raises(ValidationError):
        validate("run", run | {"analysis_id": "H01"})
    with pytest.raises(ValidationError, match="Git commit SHA"):
        validate("team-run", run | {"data_category": "UNKNOWN"})
