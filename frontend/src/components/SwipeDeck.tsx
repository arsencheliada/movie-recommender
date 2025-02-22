import { useCallback, useEffect, useState } from "react";
import { api, type FeedMovie, type RatingValue } from "../api";
import { Poster } from "./Poster";

const KEYS: Record<string, RatingValue> = { ArrowLeft: -1, ArrowDown: 0, ArrowRight: 1 };

export const SwipeDeck = () => {
  const [movie, setMovie] = useState<FeedMovie | null>(null);
  const [isDone, setIsDone] = useState(false);
  const [isBusy, setIsBusy] = useState(true);
  const [count, setCount] = useState(0);

  const loadNext = useCallback(async () => {
    setIsBusy(true);
    const next = await api.next();
    setMovie(next);
    setIsDone(next === null);
    setIsBusy(false);
  }, []);

  const rate = useCallback(
    async (value: RatingValue) => {
      if (!movie || isBusy) return;
      setIsBusy(true);
      await api.rate(movie.id, value);
      setCount((c) => c + 1);
      loadNext();
    },
    [movie, isBusy, loadNext],
  );

  useEffect(() => {
    loadNext();
  }, [loadNext]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key in KEYS) rate(KEYS[event.key]);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [rate]);

  if (isDone) return <p className="empty">You have rated every movie. Check “For you”.</p>;
  if (!movie) return <p className="empty">Loading…</p>;

  return (
    <section className="deck">
      <article className={`swipe-card ${isBusy ? "busy" : ""}`}>
        <Poster title={movie.title} size="large" />
        <h2>
          {movie.title} <span className="year">{movie.year}</span>
        </h2>
        <div className="genres">
          {movie.genres.map((g) => (
            <span key={g}>{g}</span>
          ))}
        </div>
        <p className="reason">{movie.reason}</p>
      </article>
      <div className="actions">
        <button className="dislike" onClick={() => rate(-1)} title="← Dislike">
          ✕
        </button>
        <button className="skip" onClick={() => rate(0)} title="↓ Haven't seen">
          ?
        </button>
        <button className="like" onClick={() => rate(1)} title="→ Like">
          ♥
        </button>
      </div>
      <p className="hint">Keyboard: ← dislike · ↓ haven't seen · → like · rated {count}</p>
    </section>
  );
};
