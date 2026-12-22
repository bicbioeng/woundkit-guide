"""
Reference DIY kit catalog + rules that pick a kit for an assessed wound.

Sources the contents are based on:
  - American Red Cross, "Anatomy of a First Aid Kit" (family of four)
    https://www.redcross.org/get-help/how-to-prepare-for-emergencies/anatomy-of-a-first-aid-kit.html
  - ANSI/ISEA Z308.1 workplace kits, Class A (common minor injuries) and Class B
    (higher-risk environments; adds e.g. wound closure strips, splinter remover, splint)
  - Mayo Clinic, "First-aid kits: Stock supplies that can save lives"
    https://www.mayoclinic.org/first-aid/first-aid-kits/basics/art-20056673
  - STOP THE BLEED bleeding-control kits (tourniquet, compressed gauze, pressure dressing,
    hemostatic gauze)

Medicines (aspirin, pain relievers, antihistamines) are deliberately left out: the app
never gives medicine advice. Categories match prompts.KIT_CATEGORIES so the app can draw
an illustration for each item and compare a user's kit photo against a reference kit.
"""

KITS = {
    "pocket": {
        "name": "Pocket kit",
        "short": "Pocket kit",
        "level": "basic",
        "for": "Small cuts, scrapes, blisters and splinters",
        "approx_cost_usd": "10-15",
        "items": [
            ("gloves", "Nitrile gloves", "2 pairs", "gloves"),
            ("adhesive_bandage", "Adhesive bandages, assorted", "10", "adhesive-bandages"),
            ("antiseptic", "Antiseptic wipes", "5", "antiseptic-wipes"),
            ("ointment", "Antibiotic ointment packets", "5", "ointment"),
            ("gauze", "Sterile gauze pads 2x2 and 4x4 in", "4", "gauze-pads"),
            ("tape", "Medical tape, small roll", "1", "tape"),
            ("tweezers", "Fine-tip tweezers", "1", "tweezers"),
        ],
    },
    "home": {
        "name": "Home kit (Red Cross list)",
        "short": "Home kit",
        "level": "basic",
        "for": "Everyday household injuries; based on the Red Cross family-of-four list",
        "approx_cost_usd": "30-45",
        "items": [
            ("gloves", "Non-latex gloves (large)", "2 pairs", "gloves"),
            ("trauma_pad", "Absorbent compress dressings 5x9 in", "2", "compress-dressing"),
            ("adhesive_bandage", "Adhesive bandages, assorted", "25", "adhesive-bandages"),
            ("tape", "Adhesive cloth tape 10 yd x 1 in", "1", "tape"),
            ("ointment", "Antibiotic ointment packets", "5", "ointment"),
            ("antiseptic", "Antiseptic wipe packets", "5", "antiseptic-wipes"),
            ("gauze", "Sterile gauze pads 3x3 in and 4x4 in", "5 + 5", "gauze-pads"),
            ("roller_bandage", "Roller bandage 3 in and 4 in", "2", "roller-bandage"),
            ("triangular_bandage", "Triangular bandages", "2", "triangular-bandage"),
            ("cold_pack", "Instant cold compress", "1", "cold-pack"),
            ("tweezers", "Tweezers", "1", "tweezers"),
            ("other", "Emergency (foil) blanket", "1", "foil-blanket"),
        ],
    },
    "advanced": {
        "name": "Advanced wound & burn kit",
        "short": "Advanced kit",
        "level": "advanced",
        "for": "Deeper cuts, punctures, bites, burns, sprains; outdoors or far from care "
               "(adds Class B-style items to the home kit)",
        "approx_cost_usd": "70-110",
        "includes": "home",
        "items": [
            ("saline_or_wash", "Sterile saline + irrigation syringe", "2 + 1", "saline"),
            ("butterfly_closure", "Wound closure strips (butterfly)", "10", "closure-strips"),
            ("non_stick_pad", "Non-stick sterile pads", "6", "nonstick-pad"),
            ("burn_gel", "Burn gel packets / hydrogel burn dressing", "4 + 1", "burn-gel"),
            ("elastic_bandage", "Elastic wrap 3 in", "1", "elastic-wrap"),
            ("scissors", "Trauma shears", "1", "trauma-shears"),
            ("other", "Aluminum finger splint (or SAM splint)", "1", "splint"),
            ("other", "Eye pad", "2", "eye-pad"),
        ],
    },
    "bleeding_control": {
        "name": "Bleeding-control kit (STOP THE BLEED style)",
        "short": "Bleeding-control kit",
        "level": "advanced",
        "for": "Life-threatening bleeding from an arm or leg while waiting for EMS. "
               "Take a STOP THE BLEED class before relying on it.",
        "approx_cost_usd": "60-120",
        "items": [
            ("gloves", "Nitrile gloves", "2 pairs", "gloves"),
            ("tourniquet", "Windlass tourniquet (CAT, SOF-T or SAM XT)", "1", "tourniquet"),
            ("gauze", "Compressed (Z-fold) gauze for wound packing", "2", "compressed-gauze"),
            ("gauze", "Hemostatic gauze (QuikClot, Celox or ChitoGauze)", "1", "hemostatic-gauze"),
            ("trauma_pad", "Emergency pressure dressing 4-6 in (Israeli-type)", "1", "pressure-dressing"),
            ("scissors", "Trauma shears", "1", "trauma-shears"),
            ("other", "Emergency (foil) blanket", "1", "foil-blanket"),
            ("other", "Permanent marker (to note tourniquet time)", "1", "marker"),
        ],
    },
}


def kit_items(kit_id: str) -> list[dict]:
    """Flatten a kit (and any kit it includes) into inventory-style dicts with stable ids."""
    kit = KITS[kit_id]
    base = kit_items(kit["includes"]) if kit.get("includes") else []
    own = [{"id": f"{kit_id}.{n}", "name": name, "category": cat, "count_text": qty,
            "img": img, "bbox": None, "from_kit": kit_id}
           for n, (cat, name, qty, img) in enumerate(kit["items"], start=1)]
    return base + own


def recommend_kit(assessment: dict | None, ctx: dict) -> dict:
    """Deterministic rules from wound assessment + user answers -> kit tier.
    Rules live in code (not the prompt) so they are auditable and testable."""
    a = assessment or {}
    wtype, sev, bleed = a.get("wound_type"), a.get("severity"), a.get("bleeding")
    how = (ctx.get("how") or "").lower()

    if ctx.get("bleeding") == "not_stopping" or bleed == "heavy":
        kid, why = "bleeding_control", "Heavy or uncontrolled bleeding needs pressure dressings, packing gauze and possibly a tourniquet."
    elif wtype == "burn" or "burn" in how:
        kid, why = "advanced", "Burns need burn gel or a non-stick dressing, not regular adhesive bandages."
    elif wtype in ("puncture", "bite", "skin_tear") or "bite" in how or "puncture" in how:
        kid, why = "advanced", "Punctures and bites need thorough flushing with saline and a non-stick dressing."
    elif wtype == "laceration" and sev != "self_care":
        kid, why = "advanced", "A larger cut may need closure strips and non-stick pads to keep the edges together."
    elif sev == "see_clinician" or bleed == "steady":
        kid, why = "home", "Bigger dressings and roller bandage are needed to cover and hold this wound."
    else:
        kid, why = "pocket", "A small, shallow wound needs only cleaning, ointment and a bandage."

    kit = KITS[kid]
    return {"id": kid, "name": kit["name"], "short": kit["short"], "level": kit["level"], "for": kit["for"],
            "approx_cost_usd": kit["approx_cost_usd"], "why": why, "items": kit_items(kid)}


# Representative photo for an item found in a user's own kit photo (used when no crop).
CATEGORY_IMG = {
    "gloves": "gloves", "antiseptic": "antiseptic-wipes", "saline_or_wash": "saline", "gauze": "gauze-pads",
    "non_stick_pad": "nonstick-pad", "adhesive_bandage": "adhesive-bandages", "roller_bandage": "roller-bandage",
    "elastic_bandage": "elastic-wrap", "tape": "tape", "ointment": "ointment", "burn_gel": "burn-gel",
    "trauma_pad": "compress-dressing", "tourniquet": "tourniquet", "scissors": "trauma-shears",
    "tweezers": "tweezers", "cold_pack": "cold-pack", "butterfly_closure": "closure-strips",
    "triangular_bandage": "triangular-bandage",
}

PRESETS = ["pocket", "home", "advanced", "bleeding_control"]


def gap_analysis(recommended: dict, user_inventory: list[dict]) -> list[str]:
    """Reference-kit items whose category does not appear in the user's photographed kit."""
    have = {it.get("category") for it in user_inventory}
    missing = []
    for it in recommended["items"]:
        if it["category"] != "other" and it["category"] not in have and it["name"] not in missing:
            missing.append(it["name"])
    return missing
