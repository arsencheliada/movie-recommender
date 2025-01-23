import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext

from movies import recommender
from movies.models import Rating, Viewer
from movies.tests.conftest import like

pytestmark = pytest.mark.django_db


def ids(recs):
    return [r.movie_id for r in recs]


def test_cold_start_falls_back_to_popularity(catalogue, viewer):
    fans = [Viewer.objects.create(name=f"fan{i}") for i in range(3)]
    for fan in fans:
        like(fan, catalogue["Up"])
    recs = recommender.recommend(viewer, limit=3)
    assert recs[0].movie_id == catalogue["Up"].id
    assert recs[0].reason == "Popular right now"


def test_content_prefers_liked_genres(catalogue, viewer):
    like(viewer, catalogue["Alien"])
    top = recommender.recommend(viewer, limit=2)
    assert set(ids(top)) == {catalogue["The Matrix"].id, catalogue["Dune"].id}
    assert top[0].reason == "You like sci-fi"


def test_disliked_genres_sink(catalogue, viewer):
    Rating.objects.create(viewer=viewer, movie=catalogue["Titanic"], value=Rating.Value.DISLIKE)
    like(viewer, catalogue["Toy Story"])
    recs = recommender.recommend(viewer, limit=10)
    assert ids(recs)[-1] == catalogue["Notebook"].id


def test_rated_movies_are_excluded(catalogue, viewer):
    like(viewer, catalogue["Alien"])
    Rating.objects.create(viewer=viewer, movie=catalogue["Up"], value=Rating.Value.SKIP)
    recs = ids(recommender.recommend(viewer, limit=10))
    assert catalogue["Alien"].id not in recs
    assert catalogue["Up"].id not in recs


def test_collaborative_signal_and_reason(catalogue, viewer):
    # Neighbours who liked Titanic also liked Toy Story; genres alone would never suggest it.
    for i in range(3):
        neighbour = Viewer.objects.create(name=f"n{i}")
        like(neighbour, catalogue["Titanic"], catalogue["Toy Story"])
    like(viewer, catalogue["Titanic"])
    recs = recommender.recommend(viewer, limit=10)
    toy = next(r for r in recs if r.movie_id == catalogue["Toy Story"].id)
    assert toy.reason == "People who liked Titanic also liked this"
    assert ids(recs).index(toy.movie_id) < ids(recs).index(catalogue["Alien"].id)


def test_results_are_cached_until_invalidated(catalogue, viewer, django_assert_num_queries):
    recommender.recommend(viewer)
    with django_assert_num_queries(0):
        recommender.recommend(viewer)
    recommender.invalidate(viewer)
    with CaptureQueriesContext(connection) as queries:
        recommender.recommend(viewer)
    assert len(queries) > 0
