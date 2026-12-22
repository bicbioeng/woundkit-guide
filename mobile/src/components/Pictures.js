// Pictures: real photos first, then colour drawings; looping action animations.
// Static drawings use react-native-svg on phones; animations (SVG + SMIL) use a WebView on
// phones and plain inline SVG on the web build.
import React, { useEffect, useMemo, useState } from "react";
import { AccessibilityInfo, Image, Platform, StyleSheet, Text, View } from "react-native";
import { SvgXml } from "react-native-svg";
import ART from "../data/art.json";
import SCENES from "../data/scenes.json";
import { ACTION_PHOTOS, ITEM_PHOTOS } from "../data/photos";
import { C, F } from "../theme";

let n = 0;
const uniq = (svg) => { n += 1; return svg.replace(/wk-/g, `wk${n}-`); }; // shared ids break hidden SVGs on web
const CATEGORY_ART = { gloves: "gloves", antiseptic: "antiseptic-wipes", saline_or_wash: "saline", gauze: "gauze-pads",
  non_stick_pad: "nonstick-pad", adhesive_bandage: "adhesive-bandages", roller_bandage: "roller-bandage", elastic_bandage: "elastic-wrap",
  tape: "tape", ointment: "ointment", burn_gel: "burn-gel", trauma_pad: "compress-dressing", tourniquet: "tourniquet", scissors: "trauma-shears",
  tweezers: "tweezers", cold_pack: "cold-pack", butterfly_closure: "closure-strips", triangular_bandage: "triangular-bandage" };

function WebSvg({ xml, style }) {
  const html = useMemo(() => uniq(xml), [xml]);
  return <div style={{ width: "100%", height: "100%", ...StyleSheet.flatten(style) }} dangerouslySetInnerHTML={{ __html: html }} />;
}

export function ItemPic({ item, style }) {
  const key = item.img || CATEGORY_ART[item.category];
  if (key && ITEM_PHOTOS[key]) return <Image source={ITEM_PHOTOS[key]} style={[st.fill, style]} resizeMode="cover" accessibilityLabel={item.name} />;
  const xml = ART[key] || SCENES.other;
  if (Platform.OS === "web") return <WebSvg xml={xml} style={style} />;
  return <SvgXml xml={xml} width="100%" height="100%" style={style} />;
}

export function ItemFig({ item, size = 96, caption }) {
  return (
    <View style={{ width: size }}>
      <View style={[st.ph, { width: size, height: size }]}><ItemPic item={item} /></View>
      <Text style={st.cap} numberOfLines={3}>{caption ?? item.name}</Text>
    </View>
  );
}

function useReduceMotion() {
  const [r, setR] = useState(false);
  useEffect(() => { AccessibilityInfo.isReduceMotionEnabled?.().then(setR).catch(() => {}); }, []);
  return r;
}

export function ActionScene({ action, style }) {
  const reduce = useReduceMotion();
  const xml = SCENES[action] || SCENES.other;
  if (Platform.OS === "web") return <WebSvg xml={xml} style={style} />;
  const { WebView } = require("react-native-webview");
  const html = `<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><style>html,body{margin:0;background:transparent}svg{width:100vw;height:100vh;display:block}</style>${xml}${reduce ? "<script>document.querySelector('svg').pauseAnimations()</script>" : ""}`;
  return <WebView originWhitelist={["*"]} source={{ html }} scrollEnabled={false} style={[{ backgroundColor: "transparent" }, style]} pointerEvents="none" />;
}

/** Big step media: real photo of the action with the animation inset, or the animation alone. */
export function StepMedia({ action }) {
  const photo = ACTION_PHOTOS[action];
  return (
    <View style={st.media}>
      {photo ? <>
        <Image source={photo} style={st.fill} resizeMode="cover" />
        <View style={st.inset}><ActionScene action={action} /></View>
      </> : <ActionScene action={action} />}
    </View>
  );
}

const st = StyleSheet.create({
  fill: { width: "100%", height: "100%" },
  ph: { borderRadius: 16, overflow: "hidden", backgroundColor: "#f2f6f6" },
  cap: { fontFamily: F.m, fontSize: 12, lineHeight: 15, color: C.muted, marginTop: 5, textAlign: "center" },
  media: { width: "100%", aspectRatio: 4 / 3, borderRadius: 24, overflow: "hidden", backgroundColor: "#e4f0f0", marginBottom: 14 },
  inset: { position: "absolute", right: 10, bottom: 10, width: "40%", aspectRatio: 4 / 3, borderRadius: 16, overflow: "hidden", borderWidth: 3, borderColor: "#fff", backgroundColor: "#e4f0f0" },
});
