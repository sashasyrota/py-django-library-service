from django.db import transaction
from rest_framework import serializers

from books_service_api.models import Book
from borrowing_service_api.models import Borrowing


class BorrowingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = ("borrowing_date", "expected_return_date", "actual_return_date", "book")


class BorrowingReadSerializer(BorrowingSerializer):
    book = serializers.SerializerMethodField()

    def get_book(self, obj):
        return obj.book.book_info


class BorrowingCreateSerializer(BorrowingSerializer):
    def validate(self, attrs):
        if not attrs["book"].inventory:
            raise serializers.ValidationError("There is no book in library")
        return attrs

    def create(self, validated_data):
        book_pk = validated_data["book"].pk
        try:
            with transaction.atomic():
                book = Book.objects.get(pk=book_pk)
                book.inventory -= 1
                book.save()
                borrowing = Borrowing.objects.create(**validated_data)
                return borrowing
        except Exception as er:
            raise serializers.ValidationError(er)
