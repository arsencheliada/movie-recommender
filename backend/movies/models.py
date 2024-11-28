import uuid

from django.db import models


class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self) -> str:
        return self.name


class Movie(models.Model):
    title = models.CharField(max_length=200)
    year = models.PositiveSmallIntegerField()
    genres = models.ManyToManyField(Genre, related_name="movies")
    overview = models.TextField(blank=True)

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.year})"


class Viewer(models.Model):
    """Anonymous profile: the client keeps the id and sends it as X-User-Id."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)


class Rating(models.Model):
    class Value(models.IntegerChoices):
        DISLIKE = -1
        SKIP = 0
        LIKE = 1

    viewer = models.ForeignKey(Viewer, on_delete=models.CASCADE, related_name="ratings")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="ratings")
    value = models.SmallIntegerField(choices=Value.choices)
    created_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["viewer", "movie"], name="one_rating_per_movie")]
        indexes = [models.Index(fields=["movie", "value"])]
