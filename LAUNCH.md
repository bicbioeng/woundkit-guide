# Launch checklist: BurnGuard on the App Store

Everything in the code is ready. These steps need **your** accounts, so they're yours to run.
Total time: about an afternoon, plus Apple's review (usually 1–3 days).

## 0. What you need
- An Apple Developer account ($99/year): https://developer.apple.com/programs/
- An Anthropic API key: https://console.anthropic.com (pay-as-you-go; one wound costs about 3 model calls)
- A free Expo account: https://expo.dev/signup
- A Render account (or any Docker host) for the back end: https://render.com
- Node 20+ and Python 3.11+ on your computer

## 1. Put the code on GitHub (your "source of truth")
```bash
cd woundkit-guide
git remote add origin https://github.com/bicbioeng/woundkit-guide.git
git push -u origin main
```

## 2. Deploy the back end
1. On Render: **New → Blueprint**, pick the repo. It reads `render.yaml`.
2. In the service's **Environment** tab, add `ANTHROPIC_API_KEY`. Never commit it.
3. Wait for the green check, then open `https://<your-service>.onrender.com/health`. You should see `{"ok": true, "mock": false}`.
4. The default limit is 20 analyses per person per hour (`RATE_PER_HOUR`). Raise it if you need to.

## 3. Point the app at it
In `mobile/eas.json`, replace `https://YOUR-API.onrender.com` (two places) with your Render URL.
To try it locally: `cd mobile && echo "EXPO_PUBLIC_API_URL=https://<your-service>.onrender.com" > .env && npm install && npx expo start`
Then scan the QR code with **Expo Go** on your iPhone.

## 4. Build for iPhone
```bash
cd mobile
npm install -g eas-cli
eas login
eas init                 # writes the projectId into app.json
eas build -p ios --profile production
```
EAS asks to create the certificates and bundle ID `com.siddhantgy.burnguard`. Answer yes.

## 5. TestFlight
`eas submit -p ios --latest` uploads the build. In App Store Connect → TestFlight, add yourself as a tester and run through the app on your iPhone:
- the camera permission prompt
- a real photo
- each kit type
- the "Yes, one of these is true" 911 path
- reminders (allow notifications, then check Settings → Notifications)

## 6. App Store Connect listing
Copy from `store/LISTING.md`:
- name, subtitle, promotional text, description and keywords
- category: **Medical**
- age rating answers
- **App Privacy** answers
- privacy policy URL: publish `store/PRIVACY.md`, for example with GitHub Pages
- screenshots: upload `store/screenshots/01.png`–`07.png` under 6.7" Display
- **App Review notes:** paste the notes section

## 7. Submit for review
Pick the TestFlight build, then **Add for Review → Submit**.
If Apple asks about guideline **1.4.1 (medical apps)**, the review notes already explain the safety design. You can also offer a short screen recording of the 911 path.

## Before a public launch (strongly recommended)
- Have a nurse, physician or EMT read `backend/prompts.py` and try 20–30 real or textbook wound photos.
- Track one number: emergencies the app marked as minor. It should be zero.

## Updating later
- Kits, drawings or photos: edit them, then run `python tools/build.py && python tools/export_mobile.py`.
- Prompts: edit `backend/prompts.py`, run `python -m pytest -q`, then redeploy Render. No app update is needed.
- App changes: bump `version` in `mobile/app.json`, run `eas build`, then `eas submit`.
