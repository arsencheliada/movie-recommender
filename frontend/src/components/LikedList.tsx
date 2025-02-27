import { useEffect, useState } from "react";
import { api, type Movie } from "../api";
import { Poster } from "./Poster";

export const LikedList = () => {
  const [movies, setMovies] = useState<Movie[] | null>(null);

  useEffect(() => {
    api.liked().then(setMovies);
  }, []);

  if (!movies) return <p className="empty">Loading…</p>;
  if (movies.length === 0) return <p className="empty">No likes yet. Go to Discover.</p>;

  return (
    <ul className="grid">
      {movies.map((movie) => (
        <li key={movie.id} className="tile">
          <Poster title={movie.title} />
          <div>
            <strong>{movie.title}</strong> <span className="year">{movie.year}</span>
            <p className="reason">{movie.genres.join(" · ")}</p>
          </div>
        </li>
      ))}
    </ul>
  );
};
