import React from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { C, F, R } from "../theme";

export function Screen({ children, footer, top, scroll = true }) {
  const ins = useSafeAreaInsets();
  const Body = scroll ? ScrollView : View;
  return (
    <View style={[s.screen, { paddingTop: ins.top + 8 }]}>
      {top}
      <Body style={{ flex: 1 }} contentContainerStyle={scroll ? s.content : undefined} keyboardShouldPersistTaps="handled">
        {scroll ? children : <View style={s.content}>{children}</View>}
      </Body>
      {footer ? <View style={[s.footer, { paddingBottom: Math.max(ins.bottom, 12) }]}>{footer}</View> : null}
    </View>
  );
}
export const H1 = ({ children, style }) => <Text style={[s.h1, style]} accessibilityRole="header">{children}</Text>;
export const H2 = ({ children, style }) => <Text style={[s.h2, style]}>{children}</Text>;
export const P = ({ children, style }) => <Text style={[s.p, style]}>{children}</Text>;
export const Muted = ({ children, style }) => <Text style={[s.muted, style]}>{children}</Text>;
export const Card = ({ children, style }) => <View style={[s.card, style]}>{children}</View>;

export function Btn({ title, onPress, kind = "primary", disabled, icon, style }) {
  const k = { primary: [s.btn, s.btnT], soft: [[s.btn, s.soft], [s.btnT, { color: C.teal }]],
    danger: [[s.btn, { backgroundColor: C.redSoft }], [s.btnT, { color: C.red }]], plain: [[s.btn, { backgroundColor: "transparent" }], [s.btnT, { color: C.teal }]] }[kind];
  return (
    <Pressable accessibilityRole="button" onPress={onPress} disabled={disabled}
      style={({ pressed }) => [k[0], disabled && { opacity: 0.35 }, pressed && { transform: [{ scale: 0.98 }] }, style]}>
      {icon}<Text style={k[1]}>{title}</Text>
    </Pressable>
  );
}
export function Option({ label, on, onPress }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="radio" accessibilityState={{ checked: on }} style={[s.opt, on && { borderColor: C.teal }]}>
      <View style={[s.radio, on && { borderColor: C.teal }]}>{on ? <View style={s.dot} /> : null}</View>
      <Text style={s.optT}>{label}</Text>
    </Pressable>
  );
}
export function Chip({ label, on, onPress }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="checkbox" accessibilityState={{ checked: on }}
      style={[s.chip, on && { borderColor: C.teal, backgroundColor: C.tealSoft }]}>
      <Text style={[s.chipT, on && { color: C.teal }]}>{label}</Text>
    </Pressable>
  );
}
export function Progress({ value, onBack }) {
  return (
    <View style={s.top}>
      {onBack ? <Pressable onPress={onBack} accessibilityLabel="Back" style={s.back}><Text style={{ fontSize: 22, color: C.teal, fontFamily: F.b }}>‹</Text></Pressable> : null}
      <View style={s.bar}><View style={[s.fill, { width: `${Math.round(value * 100)}%` }]} /></View>
    </View>
  );
}
export const Tag = ({ text, tone = "ok" }) => {
  const t = { ok: [C.okSoft, C.ok], warn: [C.amberSoft, C.amber], teal: [C.tealSoft, C.teal], grey: ["#eef0f2", C.muted] }[tone];
  return <Text style={[s.tag, { backgroundColor: t[0], color: t[1] }]}>{text}</Text>;
};

export const s = StyleSheet.create({
  screen: { flex: 1, backgroundColor: C.bg },
  content: { paddingHorizontal: 18, paddingBottom: 24, maxWidth: 560, width: "100%", alignSelf: "center" },
  footer: { paddingHorizontal: 18, paddingTop: 10, gap: 8, backgroundColor: C.bg, maxWidth: 560, width: "100%", alignSelf: "center" },
  h1: { fontFamily: F.b, fontSize: 30, lineHeight: 34, color: C.ink, marginBottom: 10 },
  h2: { fontFamily: F.b, fontSize: 20, lineHeight: 25, color: C.ink, marginBottom: 8 },
  p: { fontFamily: F.r, fontSize: 17, lineHeight: 25, color: C.ink },
  muted: { fontFamily: F.r, fontSize: 15, lineHeight: 22, color: C.muted, marginBottom: 12 },
  card: { backgroundColor: C.card, borderRadius: R.card, padding: 18, marginBottom: 12, shadowColor: "#1b2b33", shadowOpacity: 0.06, shadowRadius: 14, shadowOffset: { width: 0, height: 4 }, elevation: 1 },
  btn: { minHeight: 54, borderRadius: R.btn, paddingHorizontal: 18, backgroundColor: C.teal, alignItems: "center", justifyContent: "center", flexDirection: "row", gap: 10 },
  btnT: { fontFamily: F.s, fontSize: 17, color: "#fff" },
  soft: { backgroundColor: C.tealSoft },
  opt: { flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: C.card, borderWidth: 2, borderColor: "transparent", borderRadius: 16, padding: 14, minHeight: 56, marginBottom: 8 },
  radio: { width: 22, height: 22, borderRadius: 11, borderWidth: 2, borderColor: "#b8cccc", alignItems: "center", justifyContent: "center" },
  dot: { width: 12, height: 12, borderRadius: 6, backgroundColor: C.teal },
  optT: { fontFamily: F.m, fontSize: 16, color: C.ink, flex: 1 },
  chip: { borderWidth: 2, borderColor: "transparent", backgroundColor: C.card, borderRadius: 99, paddingHorizontal: 14, paddingVertical: 9, minHeight: 44, justifyContent: "center" },
  chipT: { fontFamily: F.m, fontSize: 15, color: C.ink },
  top: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 44, marginBottom: 8, paddingHorizontal: 18, maxWidth: 560, width: "100%", alignSelf: "center" },
  back: { width: 44, height: 44, borderRadius: 14, backgroundColor: C.card, alignItems: "center", justifyContent: "center" },
  bar: { flex: 1, height: 6, borderRadius: 6, backgroundColor: "#d4e3e2", overflow: "hidden" },
  fill: { height: "100%", backgroundColor: C.teal2, borderRadius: 6 },
  tag: { alignSelf: "flex-start", fontFamily: F.b, fontSize: 13, paddingHorizontal: 11, paddingVertical: 4, borderRadius: 99, overflow: "hidden", marginBottom: 6 },
});
