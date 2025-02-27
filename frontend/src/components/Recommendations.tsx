import { useEffect, useState } from "react";
import { api, type Recommendation } from "../api";
import { Poster } from "./Poster";

export const Recommendations = () => {
  const [items, setItems] = useState<Recommendation[] | null>(null);

  useEffect(() => {
    api.recommendations().then(setItems);
  }, []);

  if (!items) return <p className="empty">Loading…</p>;
  if (items.length === 0) return <p className="empty">Nothing left to recommend.</p>;

  return (
    <ul className="grid">
      {items.map((movie) => (
        <li key={movie.id} className="tile">
          <Poster title={movie.title} />
          <div>
            <strong>{movie.title}</strong> <span className="year">{movie.year}</span>
            <p className="reason">{movie.reason}</p>
            <div className="match" title={`score ${movie.score}`}>
              <div style={{ width: `${Math.max(5, Math.min(100, movie.score * 100))}%` }} />
            </div>
          </div>
        </li>
      ))}
    </ul>
  );
};
