"""Build the two front-end outputs from frontend/template.html.

  frontend/index.html      served by the FastAPI back end (calls /api/guide)
  dist/woundkit-app.html   single-file page that runs the prompt chain in the page through
                           Claude (claude.use("sample")); used as the iPhone/claude.ai app

Run from the project root:  python tools/build.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend import kits, pipeline, prompts  # noqa: E402
from backend.mock import mock_response  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
from scenes import ACTION_SCENES, ITEM_ART  # noqa: E402

def icons() -> dict:
    out = {}
    for f in sorted((ROOT / "frontend/icons").glob("*/*.svg")):
        s = f.read_text()
        tag_end = s.index(">", s.index("<svg")) + 1
        s = re.sub(r'\s(width|height|class)="[^"]*"', "", s[:tag_end]) + s[tag_end:]  # outer <svg> only
        s = re.sub(r"<path stroke=\"none\" d=\"M0 0h24v24H0z\" fill=\"none\"\s*/>", "", s)
        s = re.sub(r"\s+", " ", s).strip()
        out[f.stem] = s
    return out

def js_json(obj) -> str:
    return json.dumps(obj, separators=(",", ":")).replace("<", "\\u003c")

cat = {k: {**{a: b for a, b in v.items() if a != "items"}, "items": kits.kit_items(k)} for k, v in kits.KITS.items()}

def photos() -> dict:
    """Credits for photos present in frontend/img (key -> {src, what, author, license, page})."""
    credits = json.loads((ROOT / "frontend/img/credits.json").read_text() or "{}")
    return {k: {**v, "src": f"img/{k}.jpg"} for k, v in credits.items() if (ROOT / f"frontend/img/{k}.jpg").exists()}


def act_photos() -> dict:
    """Real-life photos of actions (img/act/<action>.jpg), shown with the animation inset."""
    f = ROOT / "frontend/img/act/credits.json"
    credits = json.loads(f.read_text()) if f.exists() else {}
    return {k: {**v, "src": f"img/act/{k}.jpg"} for k, v in credits.items() if (ROOT / f"frontend/img/act/{k}.jpg").exists()}

shared = ("const KITS = " + js_json(cat) + ";\nconst EMERGENCY_PLAN = " + js_json(pipeline.EMERGENCY_PLAN)
          + ";\nconst PHOTOS = " + js_json(photos()) + ";\nconst ACT_PHOTOS = " + js_json(act_photos()) + ";\nconst SCENES = " + js_json(ACTION_SCENES)
          + ";\nconst ART = " + js_json(ITEM_ART) + ";")
tpl = (ROOT / "frontend/template.html").read_text()
page = tpl.replace("/*ICONS*/", "const ICONS = " + js_json(icons()) + ";").replace("/*SHARED*/", shared)

(ROOT / "frontend/index.html").write_text(page.replace("<!--INPAGE-->", ""))

consts = "const P = " + js_json({
    "TRIAGE_SYSTEM": prompts.TRIAGE_SYSTEM, "TRIAGE_SCHEMA": prompts.TRIAGE_TOOL["input_schema"],
    "KIT_SYSTEM": prompts.KIT_SYSTEM, "KIT_SCHEMA": prompts.KIT_TOOL["input_schema"],
    "PLANNER_SYSTEM": prompts.PLANNER_SYSTEM, "PLANNER_SCHEMA": prompts.PLANNER_TOOL["input_schema"],
    "ACTIONS": prompts.ACTIONS, "EMERGENCY_PLAN": pipeline.EMERGENCY_PLAN, "DISCLAIMER": pipeline.DISCLAIMER,
    "RECOMMEND_NOTE": pipeline.RECOMMEND_NOTE, "PRESET_NOTE": pipeline.PRESET_NOTE,
    "CATEGORY_IMG": kits.CATEGORY_IMG,
    "DEMO": {"recommend": mock_response(True), "my_kit": mock_response(False)},
}) + ";"
inpage = (ROOT / "frontend/inpage.js").read_text().replace("/*CONSTS*/", consts)
(ROOT / "dist").mkdir(exist_ok=True)
(ROOT / "dist/woundkit-app.html").write_text(page.replace("<!--INPAGE-->", "<script>\n" + inpage + "\n</script>"))
import shutil
out_img = ROOT / "dist/img"
if out_img.exists():
    shutil.rmtree(out_img)
shutil.copytree(ROOT / "frontend/img", out_img, ignore=shutil.ignore_patterns("credits.json"))
print("built frontend/index.html and dist/woundkit-app.html,", len(icons()), "icons")
