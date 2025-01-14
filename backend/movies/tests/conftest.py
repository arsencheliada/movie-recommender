import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from movies.models import Genre, Movie, Rating, Viewer


@pytest.fixture(autouse=True)
def clear_cache():
    cache.clear()


@pytest.fixture()
def catalogue(db) -> dict[str, Movie]:
    spec = {
        "Alien": ["Sci-Fi", "Horror"],
        "The Matrix": ["Sci-Fi", "Action"],
        "Dune": ["Sci-Fi", "Adventure"],
        "Toy Story": ["Animation", "Family"],
        "Up": ["Animation", "Family"],
        "Titanic": ["Romance", "Drama"],
        "Notebook": ["Romance", "Drama"],
    }
    movies = {}
    for title, genres in spec.items():
        movie = Movie.objects.create(title=title, year=2000)
        movie.genres.set([Genre.objects.get_or_create(name=g)[0] for g in genres])
        movies[title] = movie
    return movies


@pytest.fixture()
def viewer(db) -> Viewer:
    return Viewer.objects.create(name="me")


@pytest.fixture()
def api(viewer) -> APIClient:
    client = APIClient()
    client.credentials(HTTP_X_USER_ID=str(viewer.id))
    return client


def like(viewer: Viewer, *movies: Movie) -> None:
    for movie in movies:
        Rating.objects.create(viewer=viewer, movie=movie, value=Rating.Value.LIKE)
