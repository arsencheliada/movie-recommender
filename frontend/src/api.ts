export const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const VIEWER_KEY = "movie-match-viewer";

export type Movie = { id: number; title: string; year: number; genres: string[]; overview: string };
export type FeedMovie = Movie & { reason: string };
export type Recommendation = FeedMovie & { score: number };
export type Viewer = { id: string; name: string };
export type RatingValue = -1 | 0 | 1;

export const viewerStore = {
  get: (): Viewer | null => JSON.parse(localStorage.getItem(VIEWER_KEY) ?? "null"),
  set: (viewer: Viewer) => localStorage.setItem(VIEWER_KEY, JSON.stringify(viewer)),
  clear: () => localStorage.removeItem(VIEWER_KEY),
};

const request = async <T>(path: string, init: RequestInit = {}): Promise<T | null> => {
  const viewer = viewerStore.get();
  const response = await fetch(`${API_URL}/api${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(viewer ? { "X-User-Id": viewer.id } : {}),
    },
  });
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.status === 204 ? null : response.json();
};

export const api = {
  createViewer: (name: string) =>
    request<Viewer>("/viewers", { method: "POST", body: JSON.stringify({ name }) }) as Promise<Viewer>,
  next: () => request<FeedMovie>("/feed/next"),
  rate: (movie: number, value: RatingValue) =>
    request<void>("/ratings", { method: "POST", body: JSON.stringify({ movie, value }) }),
  liked: async () => (await request<Movie[]>("/me/liked")) ?? [],
  recommendations: async () => (await request<Recommendation[]>("/me/recommendations")) ?? [],
};
