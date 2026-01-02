from django.db import models
from django.db.models import CASCADE

from books_service_api.models import Book
from users_service_api.models import User


class Borrowing(models.Model):
    borrowing_date = models.DateField(auto_now_add=True)
    expected_return_date = models.DateField()
    actual_return_date = models.DateField()
    book = models.OneToOneField(Book, related_name="borrowing", on_delete=CASCADE)
    user = models.ForeignKey(User, related_name="borrowing", on_delete=CASCADE)