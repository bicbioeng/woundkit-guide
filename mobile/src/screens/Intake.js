import React, { useState } from "react";
import { Image, Platform, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import * as ImagePicker from "expo-image-picker";
import { Btn, Card, Chip, H1, H2, Muted, Option, Progress, Screen, Tag } from "../components/ui";
import { ItemFig, ItemPic } from "../components/Pictures";
import { prepare, LIVE } from "../api";
import KITS from "../data/kits.json";
import { C, F } from "../theme";

const SIGNS = [
  "Bleeding won't stop after 10 minutes of firm pressure",
  "The wound is deep or gaping, or you can see fat, muscle or bone",
  "Something is stuck in the wound",
  "The person is faint, pale and sweaty, or confused",
  "A large burn, or a chemical or electrical burn",
];

export function StartScreen({ onSafe, onEmergency }) {
  return (
    <Screen footer={<>
      <Btn title="None of these, continue" onPress={onSafe} />
      <Btn title="Yes, one of these is true" kind="danger" onPress={onEmergency} />
    </>}>
      <Text style={st.brand}>BurnGuard</Text>
      <H1>Let's take care of this, one calm step at a time.</H1>
      <Muted>Take a slow breath. This takes about two minutes.</Muted>
      <Card>
        <H2>First, a quick safety check</H2>
        <Muted style={{ marginBottom: 4 }}>Is any of these true right now?</Muted>
        {SIGNS.map((t, i) => (
          <View key={i} style={[st.sign, i && { borderTopWidth: 1, borderTopColor: "#edf2f2" }]}>
            <View style={st.reddot} /><Text style={st.signT}>{t}</Text>
          </View>
        ))}
      </Card>
      {process.env.EXPO_PUBLIC_STORE_SHOTS === "1" ? null :
        <Tag text={LIVE ? "Live: photos are analysed privately" : "Demo mode: showing sample results"} tone={LIVE ? "teal" : "grey"} />}
    </Screen>
  );
}

function usePhoto() {
  const [uri, setUri] = useState(null);
  const [err, setErr] = useState("");
  async function pick(camera) {
    setErr("");
    try {
      if (camera) {
        const p = await ImagePicker.requestCameraPermissionsAsync();
        if (!p.granted) return setErr("Camera access is off. You can choose a photo from your library instead.");
      }
      const opts = { mediaTypes: ["images"], quality: 1, allowsEditing: false };
      const r = camera ? await ImagePicker.launchCameraAsync(opts) : await ImagePicker.launchImageLibraryAsync(opts);
      if (!r.canceled && r.assets?.[0]) setUri(await prepare(r.assets[0].uri));
    } catch { setErr("That photo couldn't be opened. Please try another."); }
  }
  return { uri, pick, err };
}

function PhotoBox({ uri, pick }) {
  return (
    <>
      <Pressable onPress={() => pick(Platform.OS !== "web")} style={st.drop} accessibilityRole="button" accessibilityLabel="Take a photo">
        {uri ? <Image source={{ uri }} style={StyleSheet.absoluteFill} resizeMode="cover" /> :
          <Text style={st.dropT}>{Platform.OS === "web" ? "Tap to choose a photo" : "Tap to take a photo"}</Text>}
      </Pressable>
      {Platform.OS !== "web" ? <Btn title="Choose from library instead" kind="plain" onPress={() => pick(false)} /> : null}
    </>
  );
}

export function WoundPhotoScreen({ onBack, onDone, note }) {
  const ph = usePhoto();
  return (
    <Screen top={<Progress value={0.4} onBack={onBack} />} footer={<Btn title="Continue" disabled={!ph.uri} onPress={() => onDone(ph.uri)} />}>
      <H1>Take a photo of the wound</H1>
      <Muted>Close up, in good light. The photo is only used to give you these steps.</Muted>
      {note ? <Text style={st.warn}>{note}</Text> : null}
      {ph.err ? <Text style={st.warn}>{ph.err}</Text> : null}
      <PhotoBox {...ph} />
      <View style={st.tips}>{["Good light", "Fill the frame", "Hold steady"].map((t) => <Text key={t} style={st.tip}>{t}</Text>)}</View>
    </Screen>
  );
}

export function KitScreen({ onBack, onDone }) {
  const [k, setK] = useState(null);
  const kit = KITS[k];
  return (
    <Screen top={<Progress value={0.6} onBack={onBack} />} footer={<Btn title="Continue" disabled={!k} onPress={() => onDone(k)} />}>
      <H1>Which first-aid kit do you have?</H1>
      <Muted>Pick the closest match. Your steps will use only what's in it.</Muted>
      <View style={st.grid}>
        {["pocket", "home", "advanced", "bleeding_control"].map((id) => {
          const kk = KITS[id];
          const four = kk.items.filter((i) => !/blanket|marker/i.test(i.name)).slice(0, 4);
          return (
            <Pressable key={id} onPress={() => setK(id)} style={[st.kitc, k === id && st.on]} accessibilityRole="radio" accessibilityState={{ checked: k === id }}>
              <View style={st.col}>{four.map((it) => <View key={it.id} style={st.colCell}><ItemPic item={it} /></View>)}</View>
              <Text style={st.kitT}>{kk.short}</Text>
              <Text style={st.kitS}>{kk.items.length} items · {kk.level}</Text>
            </Pressable>
          );
        })}
      </View>
      {[["photo", "My own kit", "Take a photo of it"], ["none", "I don't have a kit", "Suggest what to use or buy"]].map(([id, t, sub]) => (
        <Pressable key={id} onPress={() => setK(id)} style={[st.wide, k === id && st.on]} accessibilityRole="radio" accessibilityState={{ checked: k === id }}>
          <View style={st.wideIc}><Text style={{ fontSize: 22 }}>{id === "photo" ? "📷" : "＋"}</Text></View>
          <View><Text style={st.kitT}>{t}</Text><Text style={st.kitS}>{sub}</Text></View>
        </Pressable>
      ))}
      {kit ? (
        <Card style={{ marginTop: 4 }}>
          <Text style={[st.kitT, { marginBottom: 8 }]}>Inside the {kit.short}</Text>
          <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 10 }}>
            {kit.items.map((it) => <ItemFig key={it.id} item={it} size={92} caption={`${it.name} · ${it.count_text}`} />)}
          </View>
        </Card>
      ) : null}
    </Screen>
  );
}

export function KitPhotoScreen({ onBack, onDone, note }) {
  const ph = usePhoto();
  return (
    <Screen top={<Progress value={0.7} onBack={onBack} />} footer={<Btn title="Continue" disabled={!ph.uri} onPress={() => onDone(ph.uri)} />}>
      <H1>Take a photo of your kit</H1>
      <Muted>Spread the items out on a table so they don't overlap.</Muted>
      {note ? <Text style={st.warn}>{note}</Text> : null}
      {ph.err ? <Text style={st.warn}>{ph.err}</Text> : null}
      <PhotoBox {...ph} />
    </Screen>
  );
}

const HOW = ["Scrape or fall", "Clean cut", "Dirty or rusty object", "Heat burn", "Chemical or electrical burn", "Animal or human bite", "Puncture", "Other"];
const MORE = [["diabetes", "Has diabetes"], ["blood_thinners", "Takes blood thinners"], ["immune", "Weak immune system"], ["tetanus_unknown", "Tetanus shot over 5 years ago or unsure"]];

export function QuestionsScreen({ onBack, onDone, note }) {
  const [bleeding, setBleeding] = useState("none");
  const [how, setHow] = useState("");
  const [more, setMore] = useState({});
  const [notes, setNotes] = useState("");
  const submit = () => onDone({ how: how.toLowerCase(), bleeding, notes: notes.trim(), object_embedded: false, shock_signs: false,
    ...Object.fromEntries(MORE.map(([k]) => [k, !!more[k]])) });
  return (
    <Screen top={<Progress value={0.9} onBack={onBack} />} footer={<Btn title="Show me what to do" onPress={submit} />}>
      <H1>A few quick questions</H1>
      <Muted>They help tailor the steps. Skip any you're unsure of.</Muted>
      {note ? <Text style={st.warn}>{note}</Text> : null}
      <Text style={st.qh}>Is it bleeding?</Text>
      {[["none", "No bleeding"], ["slowing", "A little, or it slows with pressure"], ["not_stopping", "It won't slow after 10 minutes of pressure"]].map(([v, l]) =>
        <Option key={v} label={l} on={bleeding === v} onPress={() => setBleeding(v)} />)}
      <Text style={st.qh}>How did it happen?</Text>
      <View style={st.chips}>{HOW.map((h) => <Chip key={h} label={h} on={how === h} onPress={() => setHow(how === h ? "" : h)} />)}</View>
      <Text style={st.qh}>Anything else true?</Text>
      <View style={st.chips}>{MORE.map(([k, l]) => <Chip key={k} label={l} on={!!more[k]} onPress={() => setMore({ ...more, [k]: !more[k] })} />)}</View>
      <Text style={st.qh}>Anything to add? <Text style={{ fontFamily: F.r, color: C.muted }}>(optional)</Text></Text>
      <TextInput value={notes} onChangeText={setNotes} maxLength={300} multiline placeholder="e.g. happened 10 minutes ago while gardening"
        placeholderTextColor="#8a9aa1" style={st.input} />
    </Screen>
  );
}

const st = StyleSheet.create({
  brand: { fontFamily: F.b, color: C.teal, fontSize: 15, marginBottom: 10 },
  sign: { flexDirection: "row", gap: 12, alignItems: "center", paddingVertical: 9 },
  reddot: { width: 8, height: 8, borderRadius: 4, backgroundColor: C.red },
  signT: { fontFamily: F.r, fontSize: 16, lineHeight: 22, color: C.ink, flex: 1 },
  warn: { backgroundColor: C.amberSoft, color: "#5b3a00", borderRadius: 16, padding: 12, fontFamily: F.r, fontSize: 15, marginBottom: 12, overflow: "hidden" },
  drop: { width: "100%", aspectRatio: 4 / 3, borderRadius: 22, borderWidth: 2, borderStyle: "dashed", borderColor: "#b9cfcf", backgroundColor: "#f7fbfb", alignItems: "center", justifyContent: "center", overflow: "hidden" },
  dropT: { fontFamily: F.s, fontSize: 17, color: C.teal },
  tips: { flexDirection: "row", gap: 8, flexWrap: "wrap", marginTop: 12 },
  tip: { fontFamily: F.r, fontSize: 14, color: C.muted, backgroundColor: "#fff", borderRadius: 99, paddingHorizontal: 12, paddingVertical: 6, overflow: "hidden" },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 10, marginBottom: 10 },
  kitc: { width: "48%", flexGrow: 1, backgroundColor: C.card, borderRadius: 20, padding: 10, borderWidth: 2, borderColor: "transparent" },
  on: { borderColor: C.teal },
  col: { flexDirection: "row", flexWrap: "wrap", aspectRatio: 1, borderRadius: 14, overflow: "hidden", gap: 4, marginBottom: 8 },
  colCell: { width: "48.5%", height: "48.5%", backgroundColor: "#f2f6f6", overflow: "hidden" },
  kitT: { fontFamily: F.b, fontSize: 15, color: C.ink },
  kitS: { fontFamily: F.r, fontSize: 13, color: C.muted },
  wide: { flexDirection: "row", alignItems: "center", gap: 12, backgroundColor: C.card, borderRadius: 20, padding: 12, borderWidth: 2, borderColor: "transparent", marginBottom: 10 },
  wideIc: { width: 52, height: 52, borderRadius: 14, backgroundColor: C.tealSoft, alignItems: "center", justifyContent: "center" },
  qh: { fontFamily: F.b, fontSize: 17, color: C.ink, marginTop: 18, marginBottom: 8 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  input: { backgroundColor: C.card, borderRadius: 16, padding: 12, fontFamily: F.r, fontSize: 16, color: C.ink, minHeight: 70, textAlignVertical: "top" },
});
