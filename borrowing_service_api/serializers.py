import os

import requests
from django.db import transaction
from dotenv import load_dotenv
from rest_framework import serializers

from books_service_api.models import Book
from borrowing_service_api.models import Borrowing


load_dotenv()
url = (f"https://api.telegram.org/"
       f"bot{os.getenv("BOT_API_KEY")}/"
       f"sendMessage")


class BorrowingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = (
            "id",
            "borrowing_date",
            "expected_return_date",
            "actual_return_date",
            "book"
        )


class BorrowingReadSerializer(BorrowingSerializer):
    book = serializers.SerializerMethodField()

    def get_book(self, obj):
        return obj.book.book_info


class BorrowingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = ("id", "borrowing_date", "expected_return_date", "book")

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
                requests.post(url=url, data={
                    "chat_id": os.getenv("CHAT_ID"),
                    "text": "Borrowing_created"
                })
                return borrowing
        except Exception as er:
            raise serializers.ValidationError(er)


class BorrowingReturnSerializer(serializers.ModelSerializer):
    actual_return_date = serializers.DateField()

    class Meta:
        model = Borrowing
        fields = ("actual_return_date",)

    def update(self, instance, validated_data):
        instance.book.inventory += 1
        instance.actual_return_date = validated_data["actual_return_date"]
        instance.save()
        instance.book.save()
        return instance

    def validate(self, attrs):
        if self.instance.actual_return_date:
            raise serializers.ValidationError("This borrowing was be returned")
        return attrs
