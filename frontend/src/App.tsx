import { useState } from "react";
import { viewerStore, type Viewer } from "./api";
import { LikedList } from "./components/LikedList";
import { Onboarding } from "./components/Onboarding";
import { Recommendations } from "./components/Recommendations";
import { SwipeDeck } from "./components/SwipeDeck";

type Tab = "discover" | "for-you" | "liked";

const TABS: { id: Tab; label: string }[] = [
  { id: "discover", label: "Discover" },
  { id: "for-you", label: "For you" },
  { id: "liked", label: "Liked" },
];

export const App = () => {
  const [viewer, setViewer] = useState<Viewer | null>(viewerStore.get());
  const [tab, setTab] = useState<Tab>("discover");

  if (!viewer) return <Onboarding onReady={setViewer} />;

  const signOut = () => {
    viewerStore.clear();
    setViewer(null);
  };

  return (
    <main className="app">
      <header>
        <h1>Movie Match</h1>
        <nav>
          {TABS.map((t) => (
            <button key={t.id} className={tab === t.id ? "active" : undefined} onClick={() => setTab(t.id)}>
              {t.label}
            </button>
          ))}
        </nav>
        <button className="link" onClick={signOut}>
          {viewer.name} · reset
        </button>
      </header>
      {tab === "discover" && <SwipeDeck />}
      {tab === "for-you" && <Recommendations />}
      {tab === "liked" && <LikedList />}
    </main>
  );
};
