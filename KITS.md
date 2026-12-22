# Reference DIY kits

These are the four kits the app recommends from (`backend/kits.py`). Medicines are left out
on purpose, because the app doesn't give medicine advice. You can add your own.

| Kit | Level | Use it for | Approx. cost |
|---|---|---|---|
| Pocket kit | Basic | small cuts, scrapes, blisters, splinters | $10–15 |
| Home kit (Red Cross list) | Basic | everyday household injuries | $30–45 |
| Advanced wound & burn kit | Advanced | deeper cuts, punctures, bites, burns, sprains; outdoors | $70–110 |
| Bleeding-control kit | Advanced | life-threatening limb bleeding while waiting for EMS | $60–120 |

## 1. Pocket kit
Nitrile gloves (2 pairs) · adhesive bandages, assorted (10) · antiseptic wipes (5) ·
antibiotic ointment packets (5) · sterile gauze 2x2 and 4x4 in (4) · small tape roll · tweezers

## 2. Home kit (based on the American Red Cross family-of-four list)
Non-latex gloves (2 pairs) · absorbent compress dressings 5x9 in (2) · adhesive bandages,
assorted (25) · adhesive cloth tape 10 yd x 1 in · antibiotic ointment packets (5) ·
antiseptic wipes (5) · sterile gauze pads 3x3 in (5) and 4x4 in (5) · roller bandages 3 in
and 4 in · triangular bandages (2) · instant cold compress · tweezers · emergency blanket

## 3. Advanced wound & burn kit (home kit plus ANSI Class B-style additions)
Sterile saline + irrigation syringe · wound closure (butterfly) strips · non-stick pads ·
burn gel / hydrogel burn dressing · elastic wrap 3 in · trauma shears · aluminum or SAM
splint · eye pads

## 4. Bleeding-control kit (STOP THE BLEED style)
Nitrile gloves · windlass tourniquet (CAT, SOF-T or SAM XT) · compressed gauze for packing (2)
· hemostatic gauze (QuikClot, Celox or ChitoGauze) · 4–6 in pressure dressing (Israeli-type)
· trauma shears · emergency blanket · marker for the tourniquet time.
Take a STOP THE BLEED class before relying on this kit.

## How the app picks a kit (rules in code)
| Wound assessment | Kit |
|---|---|
| Bleeding heavy, or not slowing with pressure | Bleeding-control kit (and call 911) |
| Burn | Advanced |
| Puncture, bite, skin tear | Advanced |
| Cut that's more than minor | Advanced |
| "See a clinician" or steady bleeding | Home |
| Everything else (minor scrape or small cut) | Pocket |

## Sources
- American Red Cross, Anatomy of a First Aid Kit: https://www.redcross.org/get-help/how-to-prepare-for-emergencies/anatomy-of-a-first-aid-kit.html
- ANSI/ISEA Z308.1-2021 Class A/B contents (summary): https://ehs.utexas.edu/working-safely/first-aid-kit
- Mayo Clinic, First-aid kits: https://www.mayoclinic.org/first-aid/first-aid-kits/basics/art-20056673
- STOP THE BLEED kit contents (example listing): https://www.walmart.com/ip/Stop-The-Bleed-Module/685611548
