"""Hybrid recommender.

score = 0.6 * content + 0.4 * collaborative + small popularity prior

* content: how well a movie's genres match the viewer's taste vector
  (+1 per genre of every liked movie, -1 per genre of every disliked one).
* collaborative: movies liked by "neighbours", i.e. viewers whose likes overlap with ours,
  weighted by Jaccard similarity of the two like-sets.
* popularity: number of likes overall, used alone for brand-new viewers (cold start).
"""

from collections import Counter, defaultdict
from dataclasses import dataclass

from django.conf import settings
from django.core.cache import cache

from .models import Movie, Rating, Viewer

CONTENT_WEIGHT = 0.6
COLLABORATIVE_WEIGHT = 0.4
POPULARITY_WEIGHT = 0.05


@dataclass(frozen=True)
class Recommendation:
    movie_id: int
    score: float
    reason: str


def cache_key(viewer: Viewer) -> str:
    return f"recs:{viewer.id}"


def invalidate(viewer: Viewer) -> None:
    cache.delete(cache_key(viewer))


def _normalise(scores: dict[int, float]) -> dict[int, float]:
    top = max((abs(v) for v in scores.values()), default=0)
    return {k: v / top for k, v in scores.items()} if top else {}


def _taste(viewer: Viewer) -> tuple[Counter, set[int], set[int], list[str]]:
    taste: Counter = Counter()
    liked: set[int] = set()
    rated: set[int] = set()
    liked_titles: dict[int, str] = {}
    for rating in viewer.ratings.select_related("movie").prefetch_related("movie__genres"):
        rated.add(rating.movie_id)
        if rating.value == Rating.Value.LIKE:
            liked.add(rating.movie_id)
            liked_titles[rating.movie_id] = rating.movie.title
        for genre in rating.movie.genres.all():
            taste[genre.name] += rating.value
    return taste, liked, rated, liked_titles


def _content_scores(taste: Counter, candidates: list[Movie]) -> dict[int, float]:
    scores = {}
    for movie in candidates:
        names = [g.name for g in movie.genres.all()]
        if names:
            scores[movie.id] = sum(taste[name] for name in names) / len(names)
    return _normalise(scores)


def _collaborative_scores(viewer: Viewer, liked: set[int]) -> tuple[dict[int, float], dict[int, int]]:
    """Returns scores and, for each movie, the liked movie that most often co-occurs with it."""
    if not liked:
        return {}, {}
    likes_by_viewer: dict = defaultdict(set)
    for viewer_id, movie_id in Rating.objects.filter(value=Rating.Value.LIKE).exclude(viewer=viewer).values_list(
        "viewer_id", "movie_id"
    ):
        likes_by_viewer[viewer_id].add(movie_id)

    scores: dict[int, float] = defaultdict(float)
    because: dict[int, Counter] = defaultdict(Counter)
    for their_likes in likes_by_viewer.values():
        common = liked & their_likes
        if not common:
            continue
        similarity = len(common) / len(liked | their_likes)
        for movie_id in their_likes - liked:
            scores[movie_id] += similarity
            because[movie_id].update(common)
    return _normalise(scores), {m: c.most_common(1)[0][0] for m, c in because.items()}


def _popularity() -> dict[int, float]:
    counts = Counter(Rating.objects.filter(value=Rating.Value.LIKE).values_list("movie_id", flat=True))
    return _normalise(dict(counts))


def recommend(viewer: Viewer, limit: int = 10) -> list[Recommendation]:
    cached = cache.get(cache_key(viewer))
    if cached is not None:
        return cached[:limit]

    taste, liked, rated, liked_titles = _taste(viewer)
    candidates = list(Movie.objects.exclude(id__in=rated).prefetch_related("genres"))
    content = _content_scores(taste, candidates)
    collaborative, because = _collaborative_scores(viewer, liked)
    popularity = _popularity()

    results = []
    for movie in candidates:
        c, k, p = content.get(movie.id, 0.0), collaborative.get(movie.id, 0.0), popularity.get(movie.id, 0.0)
        score = CONTENT_WEIGHT * c + COLLABORATIVE_WEIGHT * k + POPULARITY_WEIGHT * p
        if not rated:
            reason = "Popular right now"
        elif k >= c and movie.id in because:
            reason = f"People who liked {liked_titles[because[movie.id]]} also liked this"
        elif c > 0:
            top_genre = max((g.name for g in movie.genres.all()), key=lambda name: taste[name])
            reason = f"You like {top_genre.lower()}"
        else:
            reason = "Something different"
        results.append(Recommendation(movie.id, round(score, 4), reason))

    results.sort(key=lambda r: (r.score, r.movie_id), reverse=True)
    cache.set(cache_key(viewer), results, settings.RECOMMENDATIONS_CACHE_SECONDS)
    return results[:limit]
