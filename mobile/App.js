import React, { useState } from "react";
import { ActivityIndicator, View } from "react-native";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider } from "react-native-safe-area-context";
import { useFonts, Figtree_400Regular, Figtree_500Medium, Figtree_600SemiBold, Figtree_700Bold } from "@expo-google-fonts/figtree";
import { KitPhotoScreen, KitScreen, QuestionsScreen, StartScreen, WoundPhotoScreen } from "./src/screens/Intake";
import { DoneScreen, EmergencyScreen, LoadingScreen, RemindersScreen, StepScreen, SummaryScreen } from "./src/screens/Results";
import { analyze, emergencyResult } from "./src/api";
import { C } from "./src/theme";

const PRESETS = ["pocket", "home", "advanced", "bleeding_control"];

export default function App() {
  const [fonts] = useFonts({ Figtree_400Regular, Figtree_500Medium, Figtree_600SemiBold, Figtree_700Bold });
  const [screen, setScreen] = useState("start");
  const [wound, setWound] = useState(null);
  const [kitChoice, setKitChoice] = useState(null);
  const [kitPhoto, setKitPhoto] = useState(null);
  const [data, setData] = useState(null);
  const [stage, setStage] = useState(1);
  const [idx, setIdx] = useState(0);
  const [note, setNote] = useState({});

  const restart = () => { setScreen("start"); setWound(null); setKitChoice(null); setKitPhoto(null); setData(null); setIdx(0); setNote({}); };
  const emergency = (flags) => { setData(emergencyResult(flags)); setScreen("emergency"); };

  async function run(ctx) {
    setScreen("load"); setStage(1); setNote({});
    try {
      const r = await analyze({ woundUri: wound, kitUri: kitChoice === "photo" ? kitPhoto : null,
        preset: PRESETS.includes(kitChoice) ? kitChoice : null, ctx, onStage: setStage });
      if (r.status === "retake") { setNote({ [r.which]: `Could you retake this photo? ${r.message || ""}` }); return setScreen(r.which === "kit" ? "kitphoto" : "photo"); }
      setData(r);
      setScreen(r.status === "emergency" ? "emergency" : "summary");
    } catch (e) { setNote({ q: e.message }); setScreen("questions"); }
  }

  if (!fonts) return <View style={{ flex: 1, backgroundColor: C.bg, alignItems: "center", justifyContent: "center" }}><ActivityIndicator color={C.teal} /></View>;

  const view = {
    start: <StartScreen onSafe={() => setScreen("photo")} onEmergency={() => emergency(["You said a serious warning sign is present."])} />,
    photo: <WoundPhotoScreen note={note.wound} onBack={() => setScreen("start")} onDone={(u) => { setWound(u); setScreen("kit"); }} />,
    kit: <KitScreen onBack={() => setScreen("photo")} onDone={(k) => { setKitChoice(k); setScreen(k === "photo" ? "kitphoto" : "questions"); }} />,
    kitphoto: <KitPhotoScreen note={note.kit} onBack={() => setScreen("kit")} onDone={(u) => { setKitPhoto(u); setScreen("questions"); }} />,
    questions: <QuestionsScreen note={note.q} onBack={() => setScreen(kitChoice === "photo" ? "kitphoto" : "kit")} onDone={run} />,
    load: <LoadingScreen stage={stage} />,
    summary: data && <SummaryScreen data={data} woundUri={wound} onStart={() => { setIdx(0); setScreen("step"); }} />,
    step: data && <StepScreen data={data} idx={idx}
      onPrev={() => (idx ? setIdx(idx - 1) : setScreen("summary"))}
      onNext={() => (idx < data.plan.steps.length - 1 ? setIdx(idx + 1) : setScreen("done"))} />,
    done: data && <DoneScreen data={data} onReview={() => { setIdx(0); setScreen("step"); }} onRemind={() => setScreen("remind")} onRestart={restart} />,
    remind: data && <RemindersScreen data={data} onBack={() => setScreen("done")} />,
    emergency: data && <EmergencyScreen data={data} onRestart={restart} />,
  }[screen];

  return (
    <SafeAreaProvider>
      <StatusBar style={screen === "emergency" ? "dark" : "dark"} />
      <View style={{ flex: 1, backgroundColor: C.bg }}>{view}</View>
    </SafeAreaProvider>
  );
}
