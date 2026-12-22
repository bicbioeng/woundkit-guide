# BurnGuard

Two modes:

- **Recommend a kit** (wound photo only): the app assesses the wound, picks one of four
  reference DIY kits (see `KITS.md`), and gives illustrated steps that use that kit.
- **Use my kit** (wound + kit photo): steps use only what's in your kit. Each item is
  cropped from your photo. The app also lists what your kit lacks compared with the
  recommended kit.

## Three ways to run it

| Version | Where | AI runs through |
|---|---|---|
| **Mobile app** (`mobile/`) | iPhone/Android via Expo, App Store ready | the back end below (your Anthropic API key) |
| **Claude web app** (`dist/woundkit-app.html`) | inside Claude on any device | your own Claude account, no server |
| **Server web app** (`frontend/`) | any browser | the back end below |

The mobile app has its own guide: see `LAUNCH.md` for deploy and App Store steps, `docs/PRD.md` for the product spec and `docs/PLAN.md` for the task plan.

## Run the back end

```bash
pip install -r requirements.txt

# Try the UI with canned data, no API key needed
MOCK=1 uvicorn backend.app:app --reload

# Real mode
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn backend.app:app --reload          # open http://localhost:8000
```

To test on a phone, run with `--host 0.0.0.0` and open `http://<your-laptop-ip>:8000`.
The camera button needs HTTPS on most phones, so use a tunnel such as `ngrok http 8000`.

Set `WOUNDKIT_MODEL` to change the model (default `claude-sonnet-5-5`).
Run the tests with `python -m pytest -q`. After editing the template, icons, prompts or kits, run `python tools/build.py`.

## How it works

```
 user answers ──► code pre-check ──(red flag)──► fixed EMERGENCY screen (no AI)
                      │
       wound photo ───┼──► [1] TRIAGE prompt ────┐  severity, wound type, red flags
         kit photo ───┴──► [2] INVENTORY prompt ─┤  items + bounding boxes + ids
                         (run in parallel)       │
                                                 ▼
                     severity == emergency? ──yes──► fixed EMERGENCY screen
                                                 │ no
                                                 ▼
                              [3] PLANNER prompt (both photos + JSON from 1 and 2)
                                                 ▼
                              code validation  ──► app: steps + item crops + kit map
```

| File | Purpose |
|---|---|
| `backend/prompts.py` | All three system prompts and their JSON tool schemas |
| `backend/pipeline.py` | Prompt chain, safety rules in code, plan validation |
| `backend/app.py` | FastAPI: `POST /api/guide` (multipart: `wound_image`, optional `kit_image`, `context`); `GET /api/kits` |
| `backend/kits.py` | Reference kit catalog, kit-picking rules, kit gap check |
| `backend/mock.py` | Canned response for `MOCK=1` |
| `frontend/template.html` | Page source: capture, care-flow strip, step scenes, kit map |
| `frontend/inpage.js` | Same prompt chain run inside the page via Claude (iPhone/claude.ai version) |
| `frontend/icons/` | Health Icons (CC0), Tabler Icons (MIT) and custom icons, with licenses |
| `tools/build.py` | Builds `frontend/index.html` (server) and `dist/woundkit-app.html` (in-page) |
| `tests/test_pipeline.py` | Offline tests using a fake Claude client |

## Prompt engineering used

1. **Prompt chaining.** Three small prompts with one job each, instead of one large
   prompt. Each stage can be tested and improved on its own.
2. **Structured output through forced tool use.** Each call sets `tool_choice` to a
   tool with a JSON schema, so the output always parses. Enums limit severity, item
   category and step action to known values.
3. **XML-tagged sections.** Rules (`<severity_rules>`) are kept apart from data
   (`<assessment>`, `<inventory>`, `<user_context>`). User text is labelled as data, which
   protects against prompt injection through the notes field.
4. **Explicit decision rules with a safety bias.** Triage gets written criteria for
   each severity level and the rule "when unsure, choose the more serious one."
5. **Grounding by ID.** The planner may cite kit items only by the IDs from stage 2.
   Code then removes any ID that doesn't exist.
6. **Few-shot example.** One worked plan fixes the tone, the step length (30 words or
   fewer) and the step order.
7. **Room to say "I don't know."** The prompts include `unknown`, `confidence` and
   `image_usable` fields so the model can ask for a retake instead of guessing.
8. **Negative constraints.** The planner is told what not to suggest: no cotton wool in
   wounds, no butter or ice on burns, no peroxide, no oral medicines.

## Safety design

- Emergencies never depend on AI-written text. Red flags from the user's answers are
  caught in code before any AI call. Red flags from triage switch the app to a fixed,
  human-written emergency plan with a one-tap call to 911.
- Code makes sure a "see a clinician" result always ends with a get-care step and that
  there are always at least three warning signs to watch for.
- Every result carries a disclaimer.

## Known limits and next steps

- Bounding boxes from a general vision model are approximate. For tighter crops, train a
  small detector (e.g. YOLO) on kit photos and pass its boxes to the planner. Your
  colony-classification pipeline would fit this well.
- Item illustrations are simple built-in SVGs and action icons are emoji. You could swap in custom SVG illustrations, or add an
  image-generation step per action.
- To ship as a native app, wrap `frontend/` in Capacitor or rebuild it in React Native.
  The backend stays the same.
- Before real users touch it, have a clinician review the prompts and test against a set
  of labelled wound photos. Track triage under-calls (true emergencies marked as minor)
  as the main metric. Apps that give medical guidance may also fall under FDA rules.

## Mobile app (Expo)

```bash
cd mobile && npm install
npx expo start            # demo mode with sample results; scan the QR code with Expo Go
EXPO_PUBLIC_API_URL=http://<your-computer-ip>:8000 npx expo start   # live, against the local back end
```
- `src/screens/Intake.js`: safety check, photos, kit picker, questions
- `src/screens/Results.js`: breathing loader, overview, steps with timer, finish, reminders, emergency
- `src/components/Pictures.js`: real photos, drawings, and looping animations (WebView on phones, inline SVG on web)
- `src/reminders.js`: aftercare notifications
- `src/data/*`: generated from the Python source by `python tools/export_mobile.py`. Don't edit by hand.
