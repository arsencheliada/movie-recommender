import json
import random
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from movies.models import Genre, Movie, Rating, Viewer

FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "movies.json"

# Synthetic audience so collaborative filtering has something to work with on a fresh install.
DEMO_TASTES = [
    {"Sci-Fi", "Action"},
    {"Animation", "Family"},
    {"Horror", "Thriller"},
    {"Romance", "Drama"},
    {"Crime", "Thriller"},
    {"Comedy"},
    {"Fantasy", "Adventure"},
]


class Command(BaseCommand):
    help = "Load the movie catalogue and (optionally) demo viewers with ratings."

    def add_arguments(self, parser):
        parser.add_argument("--demo-viewers", type=int, default=30)

    @transaction.atomic
    def handle(self, *args, demo_viewers: int, **options):
        if Movie.objects.exists():
            self.stdout.write("Catalogue already loaded, skipping.")
            return
        for item in json.loads(FIXTURE.read_text(encoding="utf-8")):
            movie = Movie.objects.create(title=item["title"], year=item["year"])
            movie.genres.set([Genre.objects.get_or_create(name=name)[0] for name in item["genres"]])

        rng = random.Random(42)
        movies = list(Movie.objects.prefetch_related("genres"))
        for index in range(demo_viewers):
            taste = DEMO_TASTES[index % len(DEMO_TASTES)]
            viewer = Viewer.objects.create(name=f"demo-{index}")
            for movie in rng.sample(movies, 20):
                matches = taste & {g.name for g in movie.genres.all()}
                value = Rating.Value.LIKE if matches and rng.random() < 0.85 else Rating.Value.DISLIKE
                Rating.objects.create(viewer=viewer, movie=movie, value=value)
        self.stdout.write(self.style.SUCCESS(f"Loaded {len(movies)} movies and {demo_viewers} demo viewers."))
