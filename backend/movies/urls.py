from django.urls import path

from . import views

urlpatterns = [
    path("viewers", views.ViewerCreateView.as_view()),
    path("movies", views.MovieListView.as_view()),
    path("feed/next", views.NextMovieView.as_view()),
    path("ratings", views.RatingView.as_view()),
    path("me/liked", views.LikedView.as_view()),
    path("me/recommendations", views.RecommendationsView.as_view()),
]
