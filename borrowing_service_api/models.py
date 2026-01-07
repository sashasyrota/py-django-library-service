from django.db import models
from django.db.models import CASCADE

from books_service_api.models import Book
from users_service_api.models import User


class Borrowing(models.Model):
    borrowing_date = models.DateField(auto_now_add=True)
    expected_return_date = models.DateField()
    actual_return_date = models.DateField(null=True)
    book = models.ForeignKey(Book, related_name="borrowing", on_delete=CASCADE)
    user = models.ForeignKey(User, related_name="borrowing", on_delete=CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "borrowing_date",
                    "expected_return_date",
                    "actual_return_date"
                ],
                name="unique_borrowing"
            ),
        ]
