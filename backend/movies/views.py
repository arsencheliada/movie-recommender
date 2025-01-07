from django.core.exceptions import ValidationError
from rest_framework import generics, status
from rest_framework.exceptions import NotAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from . import recommender
from .models import Movie, Rating, Viewer
from .serializers import MovieSerializer, RatingSerializer, ViewerSerializer


def current_viewer(request: Request) -> Viewer:
    viewer_id = request.headers.get("X-User-Id")
    try:
        return Viewer.objects.get(id=viewer_id)
    except (Viewer.DoesNotExist, ValidationError, ValueError):
        raise NotAuthenticated("Send a valid X-User-Id header (create one via POST /api/viewers).")


class ViewerCreateView(generics.CreateAPIView):
    serializer_class = ViewerSerializer


class MovieListView(generics.ListAPIView):
    queryset = Movie.objects.prefetch_related("genres")
    serializer_class = MovieSerializer
    search_fields = ["title"]
    filterset_fields = ["genres__name"]


class NextMovieView(APIView):
    """The next movie to swipe: the best-scored recommendation the viewer has not rated."""

    def get(self, request: Request) -> Response:
        recs = recommender.recommend(current_viewer(request), limit=1)
        if not recs:
            return Response(status=status.HTTP_204_NO_CONTENT)
        movie = Movie.objects.prefetch_related("genres").get(id=recs[0].movie_id)
        return Response({**MovieSerializer(movie).data, "reason": recs[0].reason})


class RatingView(APIView):
    def post(self, request: Request) -> Response:
        viewer = current_viewer(request)
        serializer = RatingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        Rating.objects.update_or_create(
            viewer=viewer,
            movie=serializer.validated_data["movie"],
            defaults={"value": serializer.validated_data["value"]},
        )
        recommender.invalidate(viewer)
        return Response(status=status.HTTP_204_NO_CONTENT)


class LikedView(generics.ListAPIView):
    serializer_class = MovieSerializer
    pagination_class = None

    def get_queryset(self):
        viewer = current_viewer(self.request)
        return Movie.objects.filter(ratings__viewer=viewer, ratings__value=Rating.Value.LIKE).prefetch_related("genres")


class RecommendationsView(APIView):
    def get(self, request: Request) -> Response:
        recs = recommender.recommend(current_viewer(request), limit=12)
        movies = Movie.objects.prefetch_related("genres").in_bulk([r.movie_id for r in recs])
        return Response(
            [{**MovieSerializer(movies[r.movie_id]).data, "score": r.score, "reason": r.reason} for r in recs]
        )
