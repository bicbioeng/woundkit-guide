"""Offline tests: a fake client stands in for Claude.  Run:  python -m pytest -q"""

import asyncio
from types import SimpleNamespace

from backend.pipeline import EMERGENCY_PLAN, run_pipeline, validate_plan

PNG = (b"\x89PNG", "image/png")


class FakeClient:
    """Returns a canned tool_use payload per tool name."""
    def __init__(self, payloads):
        self.payloads, self.calls = payloads, []
        self.messages = SimpleNamespace(create=self._create)

    async def _create(self, **kw):
        name = kw["tools"][0]["name"]
        self.calls.append(name)
        return SimpleNamespace(content=[SimpleNamespace(type="tool_use", name=name, input=self.payloads[name])])


TRIAGE = {"image_usable": True, "image_problem": "", "wound_type": "laceration",
          "body_location": "left hand", "bleeding": "oozing", "contamination": "clean",
          "red_flags": ["wound on the hand"], "severity": "see_clinician",
          "confidence": 0.7, "observations": "Small cut on the palm."}
KIT = {"image_usable": True, "image_problem": "", "items": [
    {"name": "gloves", "category": "gloves", "count": 2, "bbox": [0.1, 0.1, 0.3, 0.3], "confidence": 0.9},
    {"name": "gauze", "category": "gauze", "count": 4, "bbox": [0.5, 0.5, 0.4, 0.9], "confidence": 0.9},
]}
PLAN = {"summary": "Cut on left hand.", "missing_items": [], "watch_for": ["pus"], "steps": [
    {"title": "Gloves", "instruction": "Put on gloves.", "action": "gloves", "item_ids": ["i1"]},
    {"title": "Press", "instruction": "Press gauze.", "action": "pressure", "item_ids": ["i2", "i99"]},
]}


def run(ctx, payloads=None):
    client = FakeClient(payloads or {"report_wound_assessment": TRIAGE,
                                     "record_kit_inventory": KIT, "write_care_plan": PLAN})
    return asyncio.run(run_pipeline(PNG, PNG, ctx, client=client)), client


def test_precheck_skips_ai_for_uncontrolled_bleeding():
    out, client = run({"bleeding": "not_stopping"})
    assert out["status"] == "emergency" and client.calls == []
    assert out["plan"] is EMERGENCY_PLAN


def test_full_chain_validates_ids_and_adds_clinician_step():
    out, client = run({"bleeding": "slowing"})
    assert out["status"] == "ok"
    assert set(client.calls) == {"report_wound_assessment", "record_kit_inventory", "write_care_plan"}
    steps = out["plan"]["steps"]
    assert steps[1]["item_ids"] == ["i2"]              # invented id i99 removed
    assert steps[-1]["action"] == "seek_care"          # see_clinician enforced in code
    assert len(out["plan"]["watch_for"]) >= 3          # defaults filled
    assert out["inventory"][1]["bbox"] is None         # invalid box (x1 < x0) dropped


def test_model_emergency_uses_fixed_plan():
    t = dict(TRIAGE, severity="emergency", red_flags=["deep gaping wound"])
    out, client = run({}, {"report_wound_assessment": t, "record_kit_inventory": KIT, "write_care_plan": PLAN})
    assert out["status"] == "emergency" and "write_care_plan" not in client.calls


def test_bad_photo_asks_for_retake():
    t = dict(TRIAGE, image_usable=False, image_problem="too blurry")
    out, _ = run({}, {"report_wound_assessment": t, "record_kit_inventory": KIT, "write_care_plan": PLAN})
    assert out == {"status": "retake", "which": "wound", "message": "too blurry"}


def test_validate_unknown_action():
    p = validate_plan({"steps": [{"title": "x", "instruction": "y", "action": "dance", "item_ids": []}],
                       "watch_for": []}, [], "self_care")
    assert p["steps"][0]["action"] == "other"


# ---------------- kit catalog / recommend mode ----------------
from backend.kits import KITS, gap_analysis, kit_items, recommend_kit  # noqa: E402
from backend.prompts import KIT_CATEGORIES  # noqa: E402


def test_catalog_categories_valid_and_advanced_includes_home():
    for kid in KITS:
        for it in kit_items(kid):
            assert it["category"] in KIT_CATEGORIES
    adv = {it["id"] for it in kit_items("advanced")}
    assert {it["id"] for it in kit_items("home")} <= adv


def test_recommend_rules():
    assert recommend_kit({"wound_type": "abrasion", "severity": "self_care", "bleeding": "oozing"}, {})["id"] == "pocket"
    assert recommend_kit({"wound_type": "burn", "severity": "self_care"}, {})["id"] == "advanced"
    assert recommend_kit({"wound_type": "bite", "severity": "see_clinician"}, {})["id"] == "advanced"
    assert recommend_kit({"wound_type": "laceration", "severity": "self_care", "bleeding": "steady"}, {})["id"] == "home"
    assert recommend_kit(None, {"bleeding": "not_stopping"})["id"] == "bleeding_control"


def test_recommend_mode_runs_triage_and_planner_only():
    client = FakeClient({"report_wound_assessment": TRIAGE, "write_care_plan": {
        "summary": "x", "missing_items": [], "watch_for": [], "steps": [
            {"title": "t", "instruction": "i", "action": "cover", "item_ids": ["advanced.3", "bogus"]}]}})
    out = asyncio.run(run_pipeline(PNG, None, {}, client=client))
    assert client.calls == ["report_wound_assessment", "write_care_plan"]
    assert out["mode"] == "recommend" and out["recommended_kit"]["id"] == "advanced"
    assert out["plan"]["steps"][0]["item_ids"] == ["advanced.3"]


def test_gap_analysis():
    rec = recommend_kit({"wound_type": "abrasion", "severity": "self_care"}, {})
    gaps = gap_analysis(rec, [{"category": "gloves"}, {"category": "adhesive_bandage"}])
    assert "Antiseptic wipes" in gaps and "Nitrile gloves" not in gaps


def test_preset_mode_uses_chosen_kit_and_lists_upgrade():
    client = FakeClient({"report_wound_assessment": TRIAGE, "write_care_plan": {
        "summary": "x", "missing_items": [], "watch_for": [], "steps": [
            {"title": "t", "instruction": "i", "action": "cover", "item_ids": ["pocket.5", "advanced.3"]}]}})
    out = asyncio.run(run_pipeline(PNG, None, {}, client=client, preset="pocket"))
    assert out["mode"] == "preset" and out["inventory"][0]["id"] == "pocket.1"
    assert out["plan"]["steps"][0]["item_ids"] == ["pocket.5"]        # not in chosen kit -> dropped
    assert out["recommended_kit"]["id"] == "advanced"                  # see_clinician laceration
    assert "Non-stick sterile pads" in out["kit_gaps"]
    assert all(it["img"] for it in out["inventory"])


def test_provider_selection(monkeypatch):
    from backend import pipeline
    for k in ("WOUNDKIT_PROVIDER", "AWS_BEARER_TOKEN_BEDROCK", "AWS_ACCESS_KEY_ID", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    assert pipeline.provider() == "anthropic"
    monkeypatch.setenv("AWS_BEARER_TOKEN_BEDROCK", "x")
    assert pipeline.provider() == "bedrock"
    monkeypatch.setenv("WOUNDKIT_PROVIDER", "anthropic")
    assert pipeline.provider() == "anthropic"
