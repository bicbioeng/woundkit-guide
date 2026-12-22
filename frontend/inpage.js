// ===== In-page version: the same 3-stage prompt chain as backend/pipeline.py, run through
// Claude on the viewer's own account (claude.use("sample")). No server, no API key. =====
/*CONSTS*/
let sample = null, imgMax = 0, LIVE = false;
(async () => {
  try { sample = await window.claude?.use("sample"); } catch { sample = null; }
  if (sample) { try { imgMax = (await sample.limits()).images?.maxCount || 0; } catch { imgMax = 0; } }
  LIVE = !!(sample && imgMax > 0);
  const n = $("modeNote"); n.classList.remove("hide"); n.classList.toggle("demo", !LIVE);
  n.textContent = LIVE ? "Live: Claude reads your photos privately" : "Demo mode: showing sample results";
})();

function precheck(ctx) {
  const f = [];
  if (ctx.bleeding === "not_stopping") f.push("Bleeding has not slowed with firm pressure.");
  if (ctx.shock_signs) f.push("Signs of shock reported.");
  if (ctx.object_embedded) f.push("Something is stuck in the wound.");
  return f;
}
function recommendKit(a, ctx) {
  a = a || {}; const how = (ctx.how || "").toLowerCase(); let id, why;
  if (ctx.bleeding === "not_stopping" || a.bleeding === "heavy") [id, why] = ["bleeding_control", "Heavy or uncontrolled bleeding needs pressure dressings, packing gauze and possibly a tourniquet."];
  else if (a.wound_type === "burn" || how.includes("burn")) [id, why] = ["advanced", "Burns need burn gel or a non-stick dressing, not regular adhesive bandages."];
  else if (["puncture","bite","skin_tear"].includes(a.wound_type) || how.includes("bite") || how.includes("puncture")) [id, why] = ["advanced", "Punctures and bites need thorough flushing with saline and a non-stick dressing."];
  else if (a.wound_type === "laceration" && a.severity !== "self_care") [id, why] = ["advanced", "A larger cut may need closure strips and non-stick pads to keep the edges together."];
  else if (a.severity === "see_clinician" || a.bleeding === "steady") [id, why] = ["home", "Bigger dressings and roller bandage are needed to cover and hold this wound."];
  else [id, why] = ["pocket", "A small, shallow wound needs only cleaning, ointment and a bandage."];
  return { ...KITS[id], id, why };
}
function gapsByCategory(rec, inv) {
  const have = new Set(inv.map(i => i.category)), out = [];
  for (const it of rec.items) if (it.category !== "other" && !have.has(it.category) && !out.includes(it.name)) out.push(it.name);
  return out;
}
function gapsByImg(rec, preset) {
  const have = new Set(KITS[preset].items.map(i => i.img));
  return rec.items.filter(i => !have.has(i.img)).map(i => i.name);
}
function validatePlan(plan, inv, sev) {
  const ids = new Set(inv.map(i => i.id));
  plan.steps = (plan.steps || []).map(s => ({ caution: "", timer_seconds: 0, ...s,
    item_ids: (s.item_ids || []).filter(i => ids.has(i)), action: P.ACTIONS.includes(s.action) ? s.action : "other" }));
  if (!plan.steps.length) throw { userMessage: "Claude couldn't write steps for this photo. Please try again." };
  if (sev === "see_clinician" && plan.steps.at(-1).action !== "seek_care")
    plan.steps.push({ title: "Get it checked", action: "seek_care", item_ids: [], caution: "", timer_seconds: 0,
      instruction: "See a doctor, urgent care, or nurse within 24 hours to have this wound checked." });
  plan.watch_for = plan.watch_for || []; plan.missing_items = plan.missing_items || [];
  for (const d of ["Redness, swelling, or warmth that spreads", "Pus, a bad smell, or red streaks from the wound", "Fever, or pain that gets worse after 2 days"])
    if (plan.watch_for.length < 3) plan.watch_for.push(d);
  return plan;
}
function ask(system, schema, text, images) {
  const prompt = system + "\n<output_format>\nReply with ONLY one JSON object that matches this JSON Schema. No other text.\n"
    + JSON.stringify(schema) + "\n</output_format>\n\n" + text;
  return sample.json(prompt, { images, modelTier: "default" });
}
const ctxText = ctx => "<user_context>\n" + JSON.stringify(ctx, null, 2) + "\n</user_context>";
const ERR = { not_granted: "Claude wasn't allowed to run for this page. Reopen it and choose Allow.",
  rate_limited: "You've reached a usage limit. Please wait a little and try again.", session_expired: "Please sign in to Claude again.",
  image_rejected: "One of the photos couldn't be read. Try another photo.", refused: "Claude couldn't help with these photos. Try different photos.",
  invalid_json: "The answer came back in the wrong format. Please try again." };

async function analyze({ wound, kit, preset, ctx }) {
  const mode = kit ? "my_kit" : preset ? "preset" : "recommend";
  if (!LIVE) {                                   // demo: canned results, same shapes as the server
    stage(1, "Looking at the photo…"); await new Promise(r => setTimeout(r, 1800));
    stage(3, "Writing your steps…"); await new Promise(r => setTimeout(r, 1200));
    const d = structuredClone(P.DEMO[mode === "my_kit" ? "my_kit" : "recommend"]);
    if (mode === "preset") {
      const inv = KITS[preset].items, byCat = {}; for (const it of inv) byCat[it.category] ??= it.id;
      const old = Object.fromEntries(d.inventory.map(i => [i.id, i.category]));
      for (const s of d.plan.steps) s.item_ids = s.item_ids.map(i => byCat[old[i]]).filter(Boolean);
      Object.assign(d, { mode, preset, inventory: inv, kit_gaps: d.recommended_kit.id === preset ? [] : gapsByImg(d.recommended_kit, preset) });
    }
    return d;
  }
  try {
    const flags = precheck(ctx);
    if (flags.length) return { status: "emergency", mode, red_flags: flags, plan: structuredClone(EMERGENCY_PLAN), disclaimer: P.DISCLAIMER };
    stage(1, "Looking at the photo…");
    const [triage, kitRes] = await Promise.all([
      ask(P.TRIAGE_SYSTEM, P.TRIAGE_SCHEMA, "The image is a photo of the wound.\n" + ctxText(ctx) + "\nAssess the wound in this photo.", [wound]),
      kit ? ask(P.KIT_SYSTEM, P.KIT_SCHEMA, "The image is a photo of a first-aid kit's contents. List the first-aid items in this photo.", [kit]) : null,
    ]);
    if (triage.image_usable === false) return { status: "retake", which: "wound", message: triage.image_problem };
    if (kitRes && kitRes.image_usable === false) return { status: "retake", which: "kit", message: kitRes.image_problem };
    stage(2, "Matching your kit…");
    const rec = recommendKit(triage, ctx);
    let inventory, gaps = [];
    if (kitRes) {
      inventory = (kitRes.items || []).map((it, n) => {
        let b = (it.bbox || [0, 0, 1, 1]).slice(0, 4).map(v => Math.min(Math.max(+v || 0, 0), 1));
        if (b[2] <= b[0] || b[3] <= b[1]) b = null;
        return { ...it, id: "i" + (n + 1), bbox: b, img: P.CATEGORY_IMG[it.category] || null };
      });
      gaps = gapsByCategory(rec, inventory);
    } else if (preset) { inventory = KITS[preset].items; gaps = rec.id === preset ? [] : gapsByImg(rec, preset); }
    else inventory = rec.items;
    const base = { mode, preset, assessment: triage, inventory, recommended_kit: rec, kit_gaps: gaps, disclaimer: P.DISCLAIMER };
    if (triage.severity === "emergency") return { ...base, status: "emergency", red_flags: triage.red_flags || [], plan: structuredClone(EMERGENCY_PLAN) };

    stage(3, "Writing your steps…");
    const slim = inventory.map(({ id, name, category, label_text, count, count_text }) => ({ id, name, category, label_text, count, count_text }));
    const imgs = kit && imgMax >= 2 ? [wound, kit] : [wound];
    const note = { recommend: P.RECOMMEND_NOTE, preset: P.PRESET_NOTE }[mode];
    const plan = await ask(P.PLANNER_SYSTEM, P.PLANNER_SCHEMA,
      (imgs.length === 2 ? "Image 1 is the wound photo; image 2 is the kit photo.\n" : "The image is the wound photo.\n")
      + "<assessment>\n" + JSON.stringify(triage, null, 2) + "\n</assessment>\n<inventory>\n" + JSON.stringify(slim, null, 2) + "\n</inventory>\n"
      + ctxText(ctx) + "\n" + (note ? note + "\n" : "") + "Write the care plan.", imgs);
    return { ...base, status: "ok", plan: validatePlan(plan, inventory, triage.severity) };
  } catch (e) {
    throw { userMessage: e?.userMessage || ERR[e?.code] || "Something went wrong. Please try again." };
  }
}
