// Talks to the BurnGuard back end (backend/app.py). Set EXPO_PUBLIC_API_URL to its address.
// With no URL the app runs in demo mode with sample results, so it can be tried offline.
import { Platform } from "react-native";
import * as ImageManipulator from "expo-image-manipulator";
import DEMO from "./data/demo.json";
import EMERGENCY from "./data/emergency.json";

export const API_URL = (process.env.EXPO_PUBLIC_API_URL || "").replace(/\/$/, "");
export const LIVE = !!API_URL;

export function precheck(ctx) {
  const f = [];
  if (ctx.bleeding === "not_stopping") f.push("Bleeding has not slowed with firm pressure.");
  if (ctx.shock_signs) f.push("Signs of shock reported.");
  if (ctx.object_embedded) f.push("Something is stuck in the wound.");
  return f;
}
export const emergencyResult = (flags) => ({ status: "emergency", red_flags: flags, plan: EMERGENCY.plan, disclaimer: EMERGENCY.disclaimer });

// Shrink to the size the model needs (long side 1568 px) before upload.
export async function prepare(uri) {
  const r = await ImageManipulator.manipulateAsync(uri, [{ resize: { width: 1568 } }], { compress: 0.85, format: ImageManipulator.SaveFormat.JPEG });
  return r.uri;
}
async function filePart(uri, name) {
  if (Platform.OS === "web") return await (await fetch(uri)).blob();
  return { uri, name, type: "image/jpeg" };
}

export async function analyze({ woundUri, kitUri, preset, ctx, onStage }) {
  const flags = precheck(ctx);
  if (flags.length) return emergencyResult(flags);
  if (!LIVE) {
    onStage?.(1); await sleep(1500); onStage?.(3); await sleep(1000);
    return structuredClone(kitUri ? DEMO.my_kit : preset ? DEMO[`preset_${preset}`] : DEMO.recommend);
  }
  const fd = new FormData();
  fd.append("wound_image", await filePart(woundUri, "wound.jpg"), "wound.jpg");
  if (kitUri) fd.append("kit_image", await filePart(kitUri, "kit.jpg"), "kit.jpg");
  if (preset) fd.append("kit_preset", preset);
  fd.append("context", JSON.stringify(ctx));
  onStage?.(1);
  const t = setTimeout(() => onStage?.(3), 7000);
  let res;
  try { res = await fetch(`${API_URL}/api/guide`, { method: "POST", body: fd }); }
  catch (e) { throw new Error("We couldn't reach the BurnGuard service. Check your connection and try again."); }
  finally { clearTimeout(t); }
  let data = null;
  try { data = await res.json(); } catch (e) { /* not JSON */ }
  if (data && data.status === "error") throw new Error(data.message || "The server had a problem. Please try again.");
  if (!res.ok || !data) {
    if (data && typeof data.detail === "string") throw new Error(data.detail);
    if (res.status === 429) throw new Error("Too many requests. Please wait a little and try again.");
    throw new Error(`The BurnGuard server had a problem (error ${res.status}). Please try again in a minute.`);
  }
  return data;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
