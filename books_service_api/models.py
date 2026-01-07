
from django.db import models


class Book(models.Model):
    HARD = "HD"
    SOFT = "ST"
    COVER_BOOK_CHOICES = {
        HARD: "HARD",
        SOFT: "SOFT"
    }
    inventory = models.PositiveIntegerField()
    title = models.CharField(max_length=64)
    author = models.CharField(max_length=64)
    cover = models.CharField(max_length=2, choices=COVER_BOOK_CHOICES)
    daily_fee = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def book_info(self):
        return (f"{self.id}: {self.title}: {self.author}, "
                f"cover: {self.cover}, daily_fee: {self.daily_fee}, "
                f"inventory: {self.inventory}")

    def __str__(self):
        return self.book_info
