from rest_framework import serializers

from borrowing_service_api.models import Borrowing


class BorrowingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Borrowing
        fields = ("borrowing_date", "expected_return_date", "actual_return_date", "book", "user")


class BorrowingReadSerializer(BorrowingSerializer):
    book = serializers.SerializerMethodField()
    user = serializers.SerializerMethodField()

    def get_book(self, obj):
        return obj.book.book_info

    def get_user(self, obj):
        return obj.user.user_info