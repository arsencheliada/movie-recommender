import { useState, type FormEvent } from "react";
import { api, viewerStore, type Viewer } from "../api";

type Props = { onReady: (viewer: Viewer) => void };

export const Onboarding = ({ onReady }: Props) => {
  const [name, setName] = useState("");

  const start = async (event: FormEvent) => {
    event.preventDefault();
    const viewer = await api.createViewer(name.trim() || "Guest");
    viewerStore.set(viewer);
    onReady(viewer);
  };

  return (
    <form className="onboarding" onSubmit={start}>
      <h1>Movie Match</h1>
      <p>Like or skip a few movies and get recommendations that explain themselves.</p>
      <input autoFocus placeholder="Your name" value={name} onChange={(e) => setName(e.target.value)} />
      <button className="primary">Start</button>
    </form>
  );
};
