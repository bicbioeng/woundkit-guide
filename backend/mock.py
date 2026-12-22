"""Canned response so the UI can be tried with MOCK=1 and no API key."""

import copy

from .kits import gap_analysis, recommend_kit, kit_items
from .pipeline import DISCLAIMER

MOCK_RESPONSE = {
    "status": "ok",
    "assessment": {
        "image_usable": True, "image_problem": "", "wound_type": "abrasion",
        "body_location": "right forearm", "approx_size": "about 3 x 2 cm",
        "bleeding": "oozing", "contamination": "some_dirt", "infection_signs": [],
        "red_flags": [], "severity": "self_care", "confidence": 0.8,
        "observations": "Shallow scrape with light oozing and a few specks of dirt.",
    },
    "inventory": [
        {"id": "i1", "name": "nitrile gloves", "category": "gloves", "count": 2,
         "bbox": [0.05, 0.05, 0.30, 0.35], "confidence": 0.9},
        {"id": "i2", "name": "antiseptic wipe", "category": "antiseptic", "count": 6,
         "bbox": [0.35, 0.08, 0.60, 0.30], "confidence": 0.85},
        {"id": "i3", "name": "antibiotic ointment packet", "category": "ointment", "count": 3,
         "bbox": [0.65, 0.10, 0.92, 0.32], "confidence": 0.8},
        {"id": "i4", "name": "sterile gauze pad 3x3 in", "category": "gauze", "count": 4,
         "bbox": [0.08, 0.50, 0.40, 0.90], "confidence": 0.85},
        {"id": "i5", "name": "medical tape roll", "category": "tape", "count": 1,
         "bbox": [0.55, 0.55, 0.85, 0.88], "confidence": 0.9},
    ],
    "plan": {
        "summary": "A shallow scrape on the right forearm with light oozing. Clean it, protect it, and cover it with gauze.",
        "steps": [
            {"title": "Wash hands", "action": "wash_hands", "item_ids": [], "caution": "", "timer_seconds": 20,
             "instruction": "Wash your hands with soap and water for 20 seconds."},
            {"title": "Glove up", "action": "gloves", "item_ids": ["i1"], "caution": "", "timer_seconds": 0,
             "instruction": "Put on the nitrile gloves."},
            {"title": "Stop the ooze", "action": "pressure", "item_ids": ["i4"], "caution": "", "timer_seconds": 120,
             "instruction": "Press a gauze pad gently on the scrape for a couple of minutes until the oozing stops."},
            {"title": "Rinse", "action": "rinse", "item_ids": [], "caution": "", "timer_seconds": 300,
             "instruction": "Rinse the scrape under clean running water for about 5 minutes to wash out the dirt."},
            {"title": "Clean around it", "action": "clean", "item_ids": ["i2"],
             "caution": "Wipe the skin around the scrape, not inside it.", "timer_seconds": 0,
             "instruction": "Use an antiseptic wipe on the skin around the scrape, moving away from it."},
            {"title": "Pat dry", "action": "dry", "item_ids": ["i4"], "caution": "", "timer_seconds": 0,
             "instruction": "Pat the area dry with a fresh gauze pad."},
            {"title": "Ointment", "action": "ointment", "item_ids": ["i3"], "caution": "", "timer_seconds": 0,
             "instruction": "Spread a thin layer of ointment over the scrape."},
            {"title": "Cover", "action": "cover", "item_ids": ["i4"], "caution": "", "timer_seconds": 0,
             "instruction": "Place a clean gauze pad so it covers the whole scrape."},
            {"title": "Tape it", "action": "secure", "item_ids": ["i5"], "caution": "", "timer_seconds": 0,
             "instruction": "Tape all four edges of the gauze to the skin, keeping tape off the scrape."},
            {"title": "Aftercare", "action": "monitor", "item_ids": [], "caution": "", "timer_seconds": 0,
             "instruction": "Change the dressing once a day, or sooner if it gets wet or dirty."},
        ],
        "missing_items": [],
        "watch_for": ["Redness or swelling that spreads", "Pus, bad smell, or red streaks",
                      "Fever, or pain that gets worse after 2 days"],
    },
    "disclaimer": DISCLAIMER,
}


def mock_response(recommend: bool, preset: str | None = None) -> dict:
    r = copy.deepcopy(MOCK_RESPONSE)
    rec = recommend_kit(r["assessment"], {})
    r["recommended_kit"], r["preset"] = rec, preset
    if preset:  # map canned steps onto the chosen standard kit
        inv = kit_items(preset)
        ids = {}
        for it in inv:
            ids.setdefault(it["category"], it["id"])
        old = {it["id"]: it["category"] for it in r["inventory"]}
        for st in r["plan"]["steps"]:
            st["item_ids"] = [ids[old[i]] for i in st["item_ids"] if old[i] in ids]
        have = {it["img"] for it in inv}
        gaps = [it["name"] for it in rec["items"] if it["img"] not in have] if rec["id"] != preset else []
        r.update(mode="preset", inventory=inv, kit_gaps=gaps)
        return r
    if not recommend:
        from .kits import CATEGORY_IMG
        for it in r["inventory"]:
            it["img"] = CATEGORY_IMG.get(it["category"])
        r["mode"], r["kit_gaps"] = "my_kit", gap_analysis(rec, r["inventory"])
        return r
    # map the canned steps onto the pocket kit's catalog ids
    ids = {it["category"]: it["id"] for it in rec["items"]}
    old = {it["id"]: it["category"] for it in r["inventory"]}
    for st in r["plan"]["steps"]:
        st["item_ids"] = [ids[old[i]] for i in st["item_ids"] if old[i] in ids]
    r.update(mode="recommend", inventory=rec["items"], kit_gaps=[])
    return r
