import React, { useEffect, useMemo, useRef, useState } from "react";
import { Animated, Easing, Image, Linking, Platform, Pressable, StyleSheet, Switch, Text, View } from "react-native";
import Svg, { Circle } from "react-native-svg";
import * as Haptics from "expo-haptics";
import { Btn, Card, H1, H2, Muted, Progress, Screen, Tag } from "../components/ui";
import { ActionScene, ItemFig, StepMedia } from "../components/Pictures";
import { reminderPlan, schedule, SUPPORTED } from "../reminders";
import CREDITS from "../data/credits.json";
import { C, F } from "../theme";

const itemsFor = (data, step) => step.item_ids.map((id) => data.inventory.find((x) => x.id === id)).filter(Boolean);

// ---------- loading: slow breathing ----------
export function LoadingScreen({ stage }) {
  const v = useRef(new Animated.Value(0)).current;
  const [word, setWord] = useState("Breathe in");
  useEffect(() => {
    const loop = Animated.loop(Animated.sequence([
      Animated.timing(v, { toValue: 1, duration: 4000, easing: Easing.inOut(Easing.ease), useNativeDriver: Platform.OS !== "web" }),
      Animated.timing(v, { toValue: 0, duration: 4000, easing: Easing.inOut(Easing.ease), useNativeDriver: Platform.OS !== "web" }),
    ]));
    loop.start();
    const t = setInterval(() => setWord((w) => (w === "Breathe in" ? "Breathe out" : "Breathe in")), 4000);
    return () => { loop.stop(); clearInterval(t); };
  }, []);
  const scale = v.interpolate({ inputRange: [0, 1], outputRange: [0.72, 1] });
  const msg = ["Looking at the photo…", "Looking at the photo…", "Matching your kit…", "Writing your steps…"][stage] || "Looking at the photo…";
  return (
    <Screen scroll={false}>
      <View style={{ alignItems: "center", justifyContent: "center", flex: 1, paddingTop: 60 }}>
        <Animated.View style={[st.breath, { transform: [{ scale }] }]}><Text style={st.breathT}>{word}</Text></Animated.View>
        <Text style={st.loadMsg}>{msg}</Text>
        {["Looking at the wound", "Matching your kit", "Writing your steps"].map((t, i) => (
          <Text key={t} style={[st.stage, i + 1 === stage && { color: C.teal, fontFamily: F.s }, i + 1 < stage && { color: C.ok }]}>• {t}</Text>
        ))}
      </View>
    </Screen>
  );
}

// ---------- summary ----------
const SEV = { self_care: ["This looks like a minor wound you can care for at home.", "Minor", "ok"],
  see_clinician: ["Give first aid now, then have it checked within 24 hours.", "See a clinician within 24 h", "warn"] };

export function SummaryScreen({ data, woundUri, onStart }) {
  const sev = SEV[data.assessment.severity] || SEV.see_clinician;
  const used = useMemo(() => { const m = new Map(); for (const s of data.plan.steps) for (const it of itemsFor(data, s)) m.set(it.id, it); return [...m.values()]; }, [data]);
  return (
    <Screen footer={<Btn title="Start step 1" onPress={onStart} />}>
      <Text style={st.brand}>BurnGuard</Text>
      <H1>{sev[0]}</H1>
      <Card>
        <View style={{ flexDirection: "row", gap: 14 }}>
          {woundUri ? <Image source={{ uri: woundUri }} style={st.thumb} /> : null}
          <View style={{ flex: 1 }}><Tag text={sev[1]} tone={sev[2]} /><Text style={st.body}>{data.plan.summary}</Text></View>
        </View>
      </Card>
      {used.length ? <Card><H2 style={{ fontSize: 18 }}>You'll use</H2>
        <View style={st.row}>{used.map((it) => <ItemFig key={it.id} item={it} size={84} />)}</View></Card> : null}
      <Card>
        <H2 style={{ fontSize: 18 }}>Your {data.plan.steps.length} steps</H2>
        {data.plan.steps.map((s, i) => (
          <View key={i} style={[st.planRow, i && st.sep]}>
            <Text style={st.num}>{i + 1}</Text>
            <View style={st.planSc}><ActionScene action={s.action} /></View>
            <Text style={[st.body, { flex: 1 }]}>{s.title}</Text>
          </View>
        ))}
      </Card>
    </Screen>
  );
}

// ---------- one step ----------
function Timer({ seconds }) {
  const [left, setLeft] = useState(seconds);
  const [run, setRun] = useState(false);
  useEffect(() => { setLeft(seconds); setRun(false); }, [seconds]);
  useEffect(() => {
    if (!run) return;
    const t = setInterval(() => setLeft((l) => {
      if (l <= 1) { clearInterval(t); setRun(false); Haptics.notificationAsync?.(Haptics.NotificationFeedbackType.Success).catch?.(() => {}); return 0; }
      return l - 1;
    }), 1000);
    return () => clearInterval(t);
  }, [run]);
  const Cc = 194.8, off = Cc * (1 - left / seconds);
  const fmt = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;
  return (
    <View style={st.timer}>
      <View style={{ width: 72, height: 72 }}>
        <Svg width={72} height={72} viewBox="0 0 72 72" style={{ transform: [{ rotate: "-90deg" }] }}>
          <Circle cx={36} cy={36} r={31} stroke="#dbe9e9" strokeWidth={7} fill="none" />
          <Circle cx={36} cy={36} r={31} stroke={C.teal2} strokeWidth={7} fill="none" strokeLinecap="round" strokeDasharray={`${Cc}`} strokeDashoffset={off} />
        </Svg>
        <Text style={st.timeT}>{fmt}</Text>
      </View>
      <Btn kind="soft" style={{ flex: 1 }} title={left === 0 ? "Done, restart?" : run ? "Pause" : left < seconds ? "Resume" : "Start timer"}
        onPress={() => { if (left === 0) { setLeft(seconds); setRun(true); } else setRun(!run); }} />
    </View>
  );
}

export function StepScreen({ data, idx, onPrev, onNext }) {
  const steps = data.plan.steps, step = steps[idx], items = itemsFor(data, step);
  return (
    <Screen top={<Progress value={(idx + 1) / steps.length} onBack={onPrev} />}
      footer={<View style={{ flexDirection: "row", gap: 10 }}>
        <Btn kind="soft" title={idx === 0 ? "Overview" : "Back"} onPress={onPrev} style={{ flex: 0.55 }} />
        <Btn title={idx === steps.length - 1 ? "Finish" : "Next"} onPress={onNext} style={{ flex: 1 }} />
      </View>}>
      <StepMedia key={idx} action={step.action} />
      {items.length ? <>
        <Text style={st.needH}>You'll need</Text>
        <View style={[st.row, { marginBottom: 12 }]}>{items.map((it) => <ItemFig key={it.id} item={it} size={100} />)}</View>
      </> : null}
      <Text style={st.count}>Step {idx + 1} of {steps.length}</Text>
      <Text style={st.title}>{step.title}</Text>
      <Text style={st.instr}>{step.instruction}</Text>
      {step.caution ? <Text style={st.warn}>{step.caution}</Text> : null}
      {step.timer_seconds ? <Timer seconds={step.timer_seconds} /> : null}
    </Screen>
  );
}

// ---------- done ----------
function dedupe(list) {
  const out = [];
  for (const x of list) { const l = x.toLowerCase(); const j = out.findIndex((o) => o.toLowerCase().includes(l) || l.includes(o.toLowerCase()));
    if (j < 0) out.push(x); else if (x.length > out[j].length) out[j] = x; }
  return out;
}

export function DoneScreen({ data, onReview, onRemind, onRestart }) {
  const rec = data.recommended_kit, gaps = data.kit_gaps || [];
  const byName = new Map((rec?.items || []).map((i) => [i.name, i]));
  const showRec = data.mode === "recommend" && rec;
  const showGaps = !showRec && gaps.length && rec;
  return (
    <Screen footer={<>
      <Btn title="Set aftercare reminders" onPress={onRemind} />
      <Btn kind="soft" title="Review the steps again" onPress={onReview} />
    </>}>
      <View style={{ flexDirection: "row", gap: 12, alignItems: "center", marginBottom: 6 }}>
        <View style={st.ck}><Text style={{ color: C.ok, fontSize: 26, fontFamily: F.b }}>✓</Text></View>
        <H1 style={{ flex: 1, marginBottom: 0 }}>You've finished the steps.</H1>
      </View>
      <Muted style={{ marginTop: 6 }}>Well done. Rest the area and keep the dressing clean and dry.</Muted>
      <Card>
        <H2 style={{ fontSize: 18 }}>Get medical care if you notice</H2>
        {dedupe(data.plan.watch_for || []).map((w, i) => (
          <View key={i} style={[st.watch, i && st.sep]}><View style={st.adot} /><Text style={[st.body, { flex: 1 }]}>{w}</Text></View>
        ))}
      </Card>
      {showRec || showGaps ? (
        <Card>
          <H2 style={{ fontSize: 18 }}>{showRec ? `Kit to keep at home: ${rec.short}` : "Good to add to your kit"}</H2>
          <Muted>{showRec ? `${rec.why} About $${rec.approx_cost_usd}.` : `For a wound like this, the ${rec.short} works better. ${rec.why}`}</Muted>
          <View style={st.row}>{(showRec ? rec.items : gaps.map((g) => byName.get(g) || { id: g, name: g, category: "other" }))
            .map((it) => <ItemFig key={it.id} item={it} size={88} />)}</View>
        </Card>
      ) : null}
      <Muted style={{ fontSize: 14 }}>{data.disclaimer}</Muted>
      <Btn kind="plain" title="Start over" onPress={onRestart} />
      <Credits />
    </Screen>
  );
}

function Credits() {
  const [open, setOpen] = useState(false);
  const all = [...Object.values(CREDITS.items), ...Object.values(CREDITS.actions)];
  return (
    <View style={{ marginTop: 8 }}>
      <Pressable onPress={() => setOpen(!open)} style={{ minHeight: 44, justifyContent: "center" }}><Text style={[st.small, { color: C.teal, fontFamily: F.s }]}>Sources and credits</Text></Pressable>
      {open ? <Text style={st.small}>{all.map((c) => `${c.what}: ${c.author} (${c.license})`).join("\n")}{"\n"}Illustrations and animations drawn for BurnGuard.{"\n\n"}First-aid guidance follows the American Red Cross, Mayo Clinic, ANSI/ISEA Z308.1 kit standards and STOP THE BLEED. It is not a diagnosis.</Text> : null}
    </View>
  );
}

// ---------- aftercare reminders ----------
export function RemindersScreen({ data, onBack }) {
  const [plan, setPlan] = useState(() => reminderPlan(data.assessment?.severity));
  const [result, setResult] = useState(null);
  const save = async () => setResult(await schedule(plan));
  return (
    <Screen top={<Progress value={1} onBack={onBack} />}
      footer={result?.ok ? <Btn title="Done" onPress={onBack} /> : <Btn title="Turn on reminders" disabled={!SUPPORTED || !plan.some((p) => p.on)} onPress={save} />}>
      <H1>Aftercare reminders</H1>
      <Muted>Wounds heal best with a clean dressing and a quick daily check. We'll nudge you on this phone. Nothing is sent anywhere.</Muted>
      <Card>
        {plan.map((p, i) => (
          <View key={p.id} style={[st.remRow, i && st.sep]}>
            <View style={{ flex: 1 }}><Text style={[st.body, { fontFamily: F.s }]}>{p.label}</Text><Text style={st.small}>{p.body}</Text></View>
            <Switch value={p.on} onValueChange={(on) => setPlan(plan.map((x) => (x.id === p.id ? { ...x, on } : x)))} trackColor={{ true: C.teal2 }} />
          </View>
        ))}
      </Card>
      {!SUPPORTED ? <Text style={st.warn}>Reminders work in the iPhone and Android app, not in the web preview.</Text> : null}
      {result?.ok ? <Text style={[st.warn, { backgroundColor: C.okSoft, color: C.ok }]}>All set: {result.count} reminders scheduled.</Text> : null}
      {result && !result.ok && result.reason === "denied" ? <Text style={st.warn}>Notifications are turned off for BurnGuard. You can allow them in Settings, then try again.</Text> : null}
    </Screen>
  );
}

// ---------- emergency ----------
export function EmergencyScreen({ data, onRestart }) {
  const call = () => Linking.openURL("tel:911").catch(() => {});
  return (
    <Screen>
      <View style={st.eband}>
        <Text style={[st.title, { color: "#fff" }]}>Call 911 now</Text>
        <Text style={[st.body, { color: "#fff" }]}>{(data.red_flags || []).join(" ") || "This may need emergency care."}</Text>
        <Pressable onPress={call} style={st.callBtn} accessibilityRole="button"><Text style={st.callT}>Call 911</Text></Pressable>
        <Text style={[st.small, { color: "#fff", textAlign: "center", marginTop: 8 }]}>Dial 911 or your local emergency number.</Text>
      </View>
      <Card>
        <H2 style={{ fontSize: 18 }}>While you wait for help</H2>
        {data.plan.steps.map((s, i) => (
          <View key={i} style={[st.planRow, i && st.sep]}>
            <View style={st.eSc}><ActionScene action={i === 0 ? "call" : s.action} /></View>
            <Text style={[st.body, { flex: 1 }]}>{s.instruction}</Text>
          </View>
        ))}
      </Card>
      <Btn kind="plain" title="Start over" onPress={onRestart} />
    </Screen>
  );
}

const st = StyleSheet.create({
  brand: { fontFamily: F.b, color: C.teal, fontSize: 15, marginBottom: 10 },
  body: { fontFamily: F.r, fontSize: 16, lineHeight: 23, color: C.ink },
  small: { fontFamily: F.r, fontSize: 13, lineHeight: 18, color: C.muted },
  breath: { width: 180, height: 180, borderRadius: 90, backgroundColor: "#a9d2d3", alignItems: "center", justifyContent: "center", marginBottom: 26 },
  breathT: { color: "#fff", fontFamily: F.s, fontSize: 16 },
  loadMsg: { fontFamily: F.s, fontSize: 20, color: C.ink, marginBottom: 18 },
  stage: { fontFamily: F.r, fontSize: 14, color: C.muted, marginBottom: 6 },
  thumb: { width: 76, height: 76, borderRadius: 18 },
  row: { flexDirection: "row", flexWrap: "wrap", gap: 10 },
  planRow: { flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 10 },
  sep: { borderTopWidth: 1, borderTopColor: "#edf2f2" },
  num: { width: 28, height: 28, borderRadius: 14, backgroundColor: C.tealSoft, color: C.teal, textAlign: "center", lineHeight: 28, fontFamily: F.b, overflow: "hidden" },
  planSc: { width: 64, height: 48, borderRadius: 10, overflow: "hidden" },
  needH: { fontFamily: F.s, fontSize: 14, color: C.muted, marginBottom: 6 },
  count: { fontFamily: F.s, fontSize: 14, color: C.teal, marginBottom: 4 },
  title: { fontFamily: F.b, fontSize: 26, lineHeight: 30, color: C.ink, marginBottom: 8 },
  instr: { fontFamily: F.r, fontSize: 20, lineHeight: 29, color: C.ink, marginBottom: 14 },
  warn: { backgroundColor: C.amberSoft, color: "#5b3a00", borderRadius: 16, padding: 12, fontFamily: F.r, fontSize: 15, marginBottom: 12, overflow: "hidden" },
  timer: { flexDirection: "row", alignItems: "center", gap: 16, backgroundColor: C.card, borderRadius: 20, padding: 12 },
  timeT: { position: "absolute", width: 72, top: 26, textAlign: "center", fontFamily: F.b, fontSize: 16, color: C.ink },
  ck: { width: 52, height: 52, borderRadius: 26, backgroundColor: C.okSoft, alignItems: "center", justifyContent: "center" },
  watch: { flexDirection: "row", gap: 10, paddingVertical: 8 },
  adot: { width: 8, height: 8, borderRadius: 4, backgroundColor: C.amber, marginTop: 8 },
  remRow: { flexDirection: "row", alignItems: "center", gap: 12, paddingVertical: 12 },
  eband: { backgroundColor: C.red, borderRadius: 24, padding: 20, marginBottom: 12 },
  callBtn: { backgroundColor: "#fff", borderRadius: 16, minHeight: 60, alignItems: "center", justifyContent: "center", marginTop: 14 },
  callT: { fontFamily: F.b, fontSize: 20, color: C.red },
  eSc: { width: 80, height: 60, borderRadius: 12, overflow: "hidden" },
});
