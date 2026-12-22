// Aftercare reminders as local notifications (no server, no account).
import { Platform } from "react-native";
import * as Notifications from "expo-notifications";

// EXPO_PUBLIC_STORE_SHOTS=1 is only for rendering App Store screenshots from the web build.
export const SUPPORTED = Platform.OS !== "web" || process.env.EXPO_PUBLIC_STORE_SHOTS === "1";
const HOUR = 3600;

Notifications.setNotificationHandler?.({
  handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: false, shouldSetBadge: false }),
});

/** The reminder plan offered after the steps. Times are seconds from now. */
export function reminderPlan(severity) {
  const plan = [
    { id: "check24", on: true, when: 24 * HOUR, title: "Check your wound", body: "Look for spreading redness, swelling, warmth, pus or red streaks. If you see any, contact a clinician.", label: "Infection check tomorrow" },
    { id: "check48", on: true, when: 48 * HOUR, title: "Wound check, day 2", body: "Is it healing? Pain should be easing. Spreading redness or fever means it's time to get it checked.", label: "Infection check in 2 days" },
    { id: "dressing", on: true, daily: 5, title: "Time to change the dressing", body: "Wash your hands, remove the old dressing, check the wound, and put on a clean one.", label: "Change the dressing daily (5 days, 9 am)" },
  ];
  if (severity === "see_clinician")
    plan.unshift({ id: "clinic", on: true, when: 2 * HOUR, title: "Have you booked a check-up?", body: "This wound should be seen by a clinician within 24 hours.", label: "Book a check-up (in 2 hours)" });
  return plan;
}

export async function schedule(plan) {
  if (!SUPPORTED) return { ok: false, reason: "web" };
  const perm = await Notifications.requestPermissionsAsync();
  if (!perm.granted) return { ok: false, reason: "denied" };
  await cancelAll();
  let count = 0;
  for (const r of plan.filter((p) => p.on)) {
    const content = { title: r.title, body: r.body, data: { woundkit: true } };
    if (r.daily) {
      for (let d = 1; d <= r.daily; d++) {
        const at = new Date(); at.setDate(at.getDate() + d); at.setHours(9, 0, 0, 0);
        await Notifications.scheduleNotificationAsync({ content, trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: at } });
        count++;
      }
    } else {
      await Notifications.scheduleNotificationAsync({ content, trigger: { type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL, seconds: r.when } });
      count++;
    }
  }
  return { ok: true, count };
}

export async function cancelAll() {
  if (!SUPPORTED) return;
  const all = await Notifications.getAllScheduledNotificationsAsync();
  for (const n of all) if (n.content?.data?.woundkit) await Notifications.cancelScheduledNotificationAsync(n.identifier);
}
