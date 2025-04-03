# Movie Match

A movie recommender with a swipe UI. Like or dislike a few movies and get recommendations that explain *why* they were picked: "You like sci-fi", "People who liked Gone Girl also liked this".

**Stack:** Django 6 · Django REST Framework · PostgreSQL · Redis (cache) · React 19 + TypeScript + Vite · Docker Compose · pytest-django

## Features

- Anonymous profile: enter a name, the client stores the viewer id and sends it as `X-User-Id`
- **Discover:** one movie at a time, like / haven't seen / dislike, keyboard `← ↓ →`
- **For you:** top 12 recommendations with a reason and a match bar
- **Liked:** everything you liked
- 56 movies in the catalogue plus 30 synthetic demo viewers, so collaborative filtering works on a fresh install

## The algorithm

`movies/recommender.py`, hybrid scoring for every movie the viewer has not rated yet:

```
score = 0.6 · content + 0.4 · collaborative + 0.05 · popularity
```

- **Content:** a taste vector over genres, +1 for every genre of a liked movie and −1 for a disliked one. A movie scores the average of its genres.
- **Collaborative:** viewers whose likes overlap with yours are neighbours, weighted by Jaccard similarity. Movies they liked (and you have not rated) collect that weight. The movie that linked you is used for the explanation.
- **Popularity:** total likes. For a brand-new viewer this is the only signal (cold start).
- Each part is normalised to `[-1, 1]` before mixing, so no signal dominates by scale.
- Results are cached per viewer (Redis in Docker, local memory otherwise) and invalidated on every new rating.

## Run with Docker

```bash
docker compose up --build
```

The backend runs migrations and seeds the catalogue on start.

- Frontend: http://localhost:5173
- API: http://localhost:8000/api/movies

## Run locally

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_movies
python manage.py runserver

cd frontend        # second terminal
npm install
npm run dev
```

## Tests

```bash
cd backend
pytest
```

15 tests: cold start, genre preference, disliked genres sinking, rated movies excluded, the collaborative signal and its explanation, caching and invalidation, plus the API (viewer header, rating flow, overwrite, validation, empty feed).

## API

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/viewers` | Create a profile `{ "name" }` → `{ "id" }` |
| `GET` | `/api/movies` | Catalogue, `?search=` and `?genres__name=` |
| `GET` | `/api/feed/next` | Next movie to rate with a reason, `204` when nothing is left |
| `POST` | `/api/ratings` | `{ "movie", "value": -1 / 0 / 1 }`, rating again overwrites |
| `GET` | `/api/me/liked` | Liked movies |
| `GET` | `/api/me/recommendations` | Top 12 with `score` and `reason` |

Every `/feed` and `/me` call needs the `X-User-Id` header.

## With more time

- Exploration: mix a few random or less-certain movies into the feed instead of always the top score
- Offline evaluation: hide part of each demo viewer's likes and measure precision@10
- Real posters and overviews from TMDB
- Move similarity computation to a periodic job once there are thousands of viewers

## Author

Arsen Cheliada
