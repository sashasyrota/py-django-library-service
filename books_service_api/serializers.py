from rest_framework import serializers

from books_service_api.models import Book

COVER_BOOK_CHOISES = (
    ('HD', 'HARD'),
    ('ST', 'SOFT'),
)


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ("id", "inventory", "title", "author", "cover", "daily_fee")
