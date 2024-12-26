from rest_framework import serializers

from .models import Movie, Rating, Viewer


class MovieSerializer(serializers.ModelSerializer):
    genres = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")

    class Meta:
        model = Movie
        fields = ["id", "title", "year", "genres", "overview"]


class ViewerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Viewer
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]


class RatingSerializer(serializers.Serializer):
    movie = serializers.PrimaryKeyRelatedField(queryset=Movie.objects.all())
    value = serializers.ChoiceField(choices=Rating.Value.choices)
