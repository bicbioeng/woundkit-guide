# BurnGuard: Product Requirements (v1.0)

## Problem
Someone has a minor wound and a first-aid kit, but doesn't know which item to use or in what order. In the moment they are stressed, and text-heavy guides add to that.

## Who it's for
Adults at home, outdoors or at work giving first aid to themselves or someone nearby. Not clinicians. Not for emergencies, which the app routes to 911.

## Core promise
Take one photo of the wound. Tell us which kit you have. Get calm, picture-by-picture steps that use only what's in your kit.

## Features (v1.0)
| # | Feature | How it should work |
|---|---|---|
| F1 | Safety check first | Five red-flag questions before anything else; "yes" goes straight to a fixed call-911 screen with no AI involved. |
| F2 | Wound photo | Camera or library; resized on device to 1568 px before upload. |
| F3 | Kit choice | Four reference kits (Pocket, Home, Advanced, Bleeding-control), "my own kit" (photo), or "no kit" (recommend one). |
| F4 | Quick questions | Bleeding (3 options), how it happened, risk factors (diabetes, blood thinners, immune, tetanus), free text. |
| F5 | AI assessment | Three-stage prompt chain (triage, kit inventory, care plan) with forced JSON output; code validates every plan. |
| F6 | Calm step flow | One step per screen: real photo or animation of the action, photos of the items needed, short instruction, timer. |
| F7 | Finish screen | Warning signs to watch for; kit suggestion or what to add to your kit. |
| F8 | Aftercare reminders | Local notifications: infection check at 24 h and 48 h, daily dressing change for 5 days, clinician reminder when needed. |
| F9 | Sources and credits | Guidance sources and photo credits visible in the app. |

## Safety requirements
- Emergencies never depend on AI text (fixed plan, decided in code and by triage rules biased to the more serious level).
- No medication doses; no oral medicines suggested.
- "See a clinician" results always end with a get-care step.
- Disclaimer on every result. Not a diagnosis.

## Privacy
No accounts. Photos are sent only to analyse this wound and are not stored by BurnGuard. Reminders stay on the device.

## Out of scope for v1.0
Wound history, accounts or sync (would need a database such as Supabase), languages other than English, clinician mode.

## Success measures
Under 2 minutes from opening to first step. Zero emergency under-calls in a labelled test set. App Store approval.
