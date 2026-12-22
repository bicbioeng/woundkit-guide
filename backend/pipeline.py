"""The prompt chain: triage + inventory (in parallel) -> planner -> code validation."""

import asyncio
import base64
import json
import os

from . import prompts
from .kits import CATEGORY_IMG, KITS, gap_analysis, kit_items, recommend_kit

class PipelineError(Exception):
    """A failure the app reports to the user. `code` and `user_message` say what went wrong in plain words."""

    def __init__(self, detail: str, code: str = "unclear_answer", user_message: str = ""):
        super().__init__(detail)
        self.code = code
        self.user_message = user_message or MESSAGES.get(code, MESSAGES["unknown"])
        if code == "unknown" and not user_message:  # no plain-words version, so show the real reason
            reason = detail.split(" failed: ", 1)[-1][:200]
            self.user_message = f"Something unexpected went wrong ({reason}). Please try again."


# What the person sees for each kind of failure. Setup problems can only be fixed by whoever runs the server.
MESSAGES = {
    "bad_region": "The app can't reach its AI service because the server's AWS region setting is wrong. "
                  "The app owner needs to fix AWS_REGION on Render.",
    "no_connection": "The app couldn't connect to its AI service. Please try again in a minute.",
    "timeout": "The AI service took too long to answer. Please try again.",
    "key_expired": "The app's AI key has expired or been turned off. The app owner needs to put a new key on Render.",
    "not_allowed": "The app's AI key isn't allowed to use this AI model. The app owner needs to check the key and WOUNDKIT_MODEL.",
    "bad_model": "The AI model the app is set to use isn't available. The app owner needs to check WOUNDKIT_MODEL.",
    "missing_setting": "The server is missing a setting it needs. The app owner needs to check its Render settings.",
    "busy": "The AI service is busy right now. Please wait a minute and try again.",
    "service_down": "The AI service is having trouble right now. Please try again in a few minutes.",
    "bad_photo": "The AI couldn't use that photo. Please try a different photo.",
    "unclear_answer": "The AI gave an answer the app couldn't use. Please try again.",
    "unknown": "Something unexpected went wrong. Please try again.",
}


def explain(err: Exception) -> str:
    """Sort an error from the AI call into one of the MESSAGES codes."""
    import anthropic
    low = str(err).lower()
    if isinstance(err, PipelineError):
        return err.code
    if isinstance(err, anthropic.APITimeoutError):
        return "timeout"
    if isinstance(err, anthropic.APIConnectionError):
        cause = f"{low} {str(err.__cause__ or '').lower()}"
        # The AI service's address is built from AWS_REGION, so "address not found" means a wrong region.
        if any(k in cause for k in ("name or service not known", "nodename nor servname", "getaddrinfo")):
            return "bad_region"
        return "no_connection"
    if isinstance(err, anthropic.AuthenticationError) or any(
            k in low for k in ("expired", "unrecognizedclient", "security token", "invalid api key")):
        return "key_expired"
    if isinstance(err, anthropic.PermissionDeniedError):
        return "not_allowed"
    if isinstance(err, anthropic.NotFoundError) or "model identifier is invalid" in low:
        return "bad_model"
    if isinstance(err, anthropic.RateLimitError) or "throttl" in low:
        return "busy"
    if isinstance(err, anthropic.InternalServerError) or (getattr(err, "status_code", 0) or 0) >= 500:
        return "service_down"
    if isinstance(err, anthropic.BadRequestError) and "image" in low:
        return "bad_photo"
    return "unknown"


# Which Claude to use. "anthropic" (default) needs ANTHROPIC_API_KEY.
# "bedrock" (AWS) needs AWS_REGION plus either AWS_BEARER_TOKEN_BEDROCK (a Bedrock API key)
# or AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY, and WOUNDKIT_MODEL set to a Bedrock model
# or inference-profile ID enabled in that AWS account.
def provider() -> str:
    p = os.getenv("WOUNDKIT_PROVIDER", "").lower()
    if p in ("anthropic", "bedrock"):
        return p
    return "bedrock" if (os.getenv("AWS_BEARER_TOKEN_BEDROCK") or os.getenv("AWS_ACCESS_KEY_ID")) and not os.getenv("ANTHROPIC_API_KEY") else "anthropic"


MODEL = os.getenv("WOUNDKIT_MODEL", "claude-sonnet-5-5")


def make_client():
    if os.getenv("AWS_BEARER_TOKEN_BEDROCK", "").startswith("sk-ant-"):
        raise PipelineError("AWS_BEARER_TOKEN_BEDROCK holds a direct Claude API key (sk-ant-...). Put it in "
                            "ANTHROPIC_API_KEY and set WOUNDKIT_PROVIDER=anthropic instead.", "missing_setting",
                            "The app's Claude API key is in the wrong setting. The app owner needs to move it to "
                            "ANTHROPIC_API_KEY on Render and set WOUNDKIT_PROVIDER to anthropic.")
    if provider() == "bedrock":
        from anthropic import AsyncAnthropicBedrock
        if not os.getenv("WOUNDKIT_MODEL"):
            raise PipelineError("Set WOUNDKIT_MODEL to the Bedrock model ID your AWS account has enabled.",
                                "missing_setting")
        return AsyncAnthropicBedrock()
    from anthropic import AsyncAnthropic
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise PipelineError("Set ANTHROPIC_API_KEY to the Claude API key.", "missing_setting",
                            "The server has no Claude API key. The app owner needs to set ANTHROPIC_API_KEY on Render.")
    return AsyncAnthropic()

DISCLAIMER = (
    "This is general first-aid guidance, not a diagnosis or medical advice. "
    "If you are unsure or the wound gets worse, contact a healthcare provider. "
    "In an emergency, call 911 (or your local emergency number)."
)

# Fixed, human-written guidance. Emergencies never depend on model-generated text.
EMERGENCY_PLAN = {
    "summary": "This wound may need emergency care. Call 911 (or your local emergency number) now.",
    "steps": [
        {"title": "Call for help", "action": "seek_care", "item_ids": [], "caution": "", "timer_seconds": 0,
         "instruction": "Call 911 or your local emergency number now, or have someone else call."},
        {"title": "Press firmly", "action": "pressure", "item_ids": [], "caution": "", "timer_seconds": 0,
         "instruction": "If it is bleeding, press a clean pad or cloth firmly on the wound and do not lift it to check."},
        {"title": "Add, don't remove", "action": "pressure", "item_ids": [], "caution": "", "timer_seconds": 0,
         "instruction": "If blood soaks through, put another pad on top and keep pressing."},
        {"title": "Leave objects in", "action": "other", "item_ids": [], "caution": "", "timer_seconds": 0,
         "instruction": "If something is stuck in the wound, do not pull it out. Pad around it."},
        {"title": "Keep them still", "action": "monitor", "item_ids": [], "caution": "", "timer_seconds": 0,
         "instruction": "Keep the person lying still and warm until help arrives."},
    ],
    "missing_items": [],
    "watch_for": [],
}


def _image_block(data: bytes, media_type: str) -> dict:
    return {"type": "image",
            "source": {"type": "base64", "media_type": media_type,
                       "data": base64.standard_b64encode(data).decode()}}


async def _call_tool(client, system: str, content: list, tool: dict, max_tokens: int = 3000) -> dict:
    """Call Claude with one tool so the answer is schema-shaped JSON. Retries once if it doesn't call it."""
    last_err = None
    for _ in range(2):
        try:
            # Newer models (Opus 5.5+) reject a forced tool_choice, so ask for the tool in the prompt.
            # They also think before answering, and that counts against max_tokens, so leave room.
            resp = await client.messages.create(
                model=MODEL, max_tokens=max_tokens + 8000,
                system=system + f"\n\nGive your answer only by calling the {tool['name']} tool, exactly once.",
                tools=[tool], tool_choice={"type": "auto"},
                messages=[{"role": "user", "content": content}],
            )
            for block in resp.content:
                if block.type == "tool_use" and block.name == tool["name"]:
                    return block.input
            last_err = PipelineError("no structured output", "unclear_answer")
        except Exception as e:  # network / rate limit / key / settings
            last_err = e
            if explain(e) in ("bad_region", "key_expired", "not_allowed", "bad_model", "bad_photo"):
                break  # trying again won't help
    raise PipelineError(f"{tool['name']} failed: {last_err}", explain(last_err)) from last_err


def format_context(ctx: dict) -> str:
    return "<user_context>\n" + json.dumps(ctx, indent=2) + "\n</user_context>"


def precheck_emergency(ctx: dict) -> list[str]:
    """Rules applied in code before any AI call, from the user's own answers."""
    flags = []
    if ctx.get("bleeding") == "not_stopping":
        flags.append("Bleeding has not slowed with firm pressure")
    if ctx.get("shock_signs"):
        flags.append("Signs of shock reported")
    if ctx.get("object_embedded"):
        flags.append("Object stuck in the wound")
    return flags


def validate_plan(plan: dict, inventory: list[dict], severity: str) -> dict:
    """Deterministic checks on the model's plan. The model is never the last word."""
    valid_ids = {it["id"] for it in inventory}
    for step in plan.get("steps", []):
        bad = [i for i in step.get("item_ids", []) if i not in valid_ids]
        step["item_ids"] = [i for i in step.get("item_ids", []) if i in valid_ids]
        if bad:
            step.setdefault("_dropped_ids", bad)
        step.setdefault("caution", "")
        step.setdefault("timer_seconds", 0)
        if step.get("action") not in prompts.ACTIONS:
            step["action"] = "other"
    if not plan.get("steps"):
        raise PipelineError("planner returned no steps", "unclear_answer")
    if severity == "see_clinician" and plan["steps"][-1].get("action") != "seek_care":
        plan["steps"].append({
            "title": "Get checked", "action": "seek_care", "item_ids": [], "caution": "",
            "timer_seconds": 0,
            "instruction": "See a doctor, urgent care, or nurse within 24 hours to have this wound checked.",
        })
    defaults = ["Redness, swelling, or warmth that spreads",
                "Pus, a bad smell, or red streaks from the wound",
                "Fever, or pain that gets worse after 2 days"]
    for d in defaults:
        if len(plan.setdefault("watch_for", [])) >= 3:
            break
        plan["watch_for"].append(d)
    return plan


PRESET_NOTE = (
    "NOTE: The user says they have the kit listed in <inventory> (a standard kit, not photographed). "
    "Use only those items, and only the ones this wound actually needs."
)

RECOMMEND_NOTE = (
    "NOTE: The user did not photograph a kit. <inventory> is the reference kit the app "
    "recommends for this wound. Write the plan as if they have these items, and use only "
    "the items that this wound actually needs."
)


def preset_gaps(recommended: dict, preset: str) -> list[str]:
    """Items of the better-suited kit that the user's chosen standard kit doesn't contain."""
    have = {it["img"] for it in kit_items(preset)}
    return [it["name"] for it in recommended["items"] if it["img"] not in have]


async def run_pipeline(wound: tuple[bytes, str], kit: tuple[bytes, str] | None, ctx: dict,
                       client=None, preset: str | None = None) -> dict:
    """Modes: kit photo -> 'my_kit'; preset kit id -> 'preset'; neither -> 'recommend'."""
    if preset is not None and preset not in KITS:
        raise PipelineError(f"unknown kit {preset}", "unknown", "That kit isn't one the app knows. Please pick a kit again.")
    mode = "my_kit" if kit is not None else ("preset" if preset else "recommend")
    flags = precheck_emergency(ctx)
    if flags:
        return {"status": "emergency", "mode": mode, "red_flags": flags, "assessment": None,
                "inventory": [], "recommended_kit": recommend_kit(None, ctx), "kit_gaps": [], "preset": preset,
                "plan": EMERGENCY_PLAN, "disclaimer": DISCLAIMER}

    if client is None:
        client = make_client()

    wound_img = _image_block(*wound)
    triage_call = _call_tool(
        client, prompts.TRIAGE_SYSTEM,
        [wound_img, {"type": "text", "text": format_context(ctx) + "\nAssess the wound in this photo."}],
        prompts.TRIAGE_TOOL, 1500)

    if mode == "my_kit":
        kit_img = _image_block(*kit)
        # Stages 1 and 2 are independent, so run them at the same time.
        triage, kit_res = await asyncio.gather(triage_call, _call_tool(
            client, prompts.KIT_SYSTEM,
            [kit_img, {"type": "text", "text": "List the first-aid items in this photo."}],
            prompts.KIT_TOOL, 4000))
    else:
        triage, kit_res = await triage_call, None

    if not triage.get("image_usable", True):
        return {"status": "retake", "which": "wound", "message": triage.get("image_problem", "")}
    if kit_res is not None and not kit_res.get("image_usable", True):
        return {"status": "retake", "which": "kit", "message": kit_res.get("image_problem", "")}

    recommended = recommend_kit(triage, ctx)

    if mode == "my_kit":
        inventory = []
        for n, it in enumerate(kit_res.get("items", []), start=1):
            it["id"] = f"i{n}"
            box = it.get("bbox") or [0, 0, 1, 1]
            box = [min(max(float(v), 0.0), 1.0) for v in box[:4]]
            if box[2] <= box[0] or box[3] <= box[1]:
                box = None
            it["bbox"] = box
            it["img"] = CATEGORY_IMG.get(it.get("category"))
            inventory.append(it)
        gaps = gap_analysis(recommended, inventory)
    elif mode == "preset":
        inventory = kit_items(preset)
        gaps = preset_gaps(recommended, preset) if recommended["id"] != preset else []
    else:
        inventory, gaps = recommended["items"], []

    base = {"mode": mode, "preset": preset, "assessment": triage, "inventory": inventory,
            "recommended_kit": recommended, "kit_gaps": gaps, "disclaimer": DISCLAIMER}

    if triage["severity"] == "emergency":
        return {**base, "status": "emergency", "red_flags": triage.get("red_flags", []),
                "plan": EMERGENCY_PLAN}

    slim_inv = [{k: it.get(k) for k in ("id", "name", "category", "label_text", "count", "count_text")
                 if it.get(k) is not None} for it in inventory]
    images = [wound_img] if kit is None else [wound_img, _image_block(*kit)]
    text = ("<assessment>\n" + json.dumps(triage, indent=2) + "\n</assessment>\n"
            "<inventory>\n" + json.dumps(slim_inv, indent=2) + "\n</inventory>\n"
            + format_context(ctx) + "\n"
            + ({"recommend": RECOMMEND_NOTE + "\n", "preset": PRESET_NOTE + "\n"}.get(mode, ""))
            + "Write the care plan.")
    plan = await _call_tool(client, prompts.PLANNER_SYSTEM,
                            images + [{"type": "text", "text": text}], prompts.PLANNER_TOOL, 3000)
    plan = validate_plan(plan, inventory, triage["severity"])
    return {**base, "status": "ok", "plan": plan}
