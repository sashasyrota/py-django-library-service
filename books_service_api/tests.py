from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.fields import DecimalField
from rest_framework.test import APIClient

from books_service_api.models import Book
from books_service_api.serializers import BookSerializer

BOOKS_LIST_URL = reverse("books_service_api:book-list")


def book_detail_url(pk: int):
    return reverse("books_service_api:book-detail", args={pk})


def sample_book(**kwargs):
    return Book.objects.create(
        title="test_title",
        author="test_author",
        cover=Book.HARD,
        daily_fee=Decimal('0.55')
    )

class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.book = sample_book()
        self.books = Book.objects.all()

    def test_book_list(self):
        result = self.client.get(BOOKS_LIST_URL)
        serializer = BookSerializer(self.books, many=True)
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        self.assertEqual(result.data, serializer.data)

    def test_book_retrieve(self):
        result = self.client.get(book_detail_url(self.book.pk))
        serializer = BookSerializer(self.book)
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        self.assertEqual(result.data, serializer.data)

    def test_book_create(self):
        result = self.client.post(BOOKS_LIST_URL, data={
            "title": "test_book",
            "author": "test_author",
            "cover": Book.HARD,
            "daily_fee": Decimal('0.55')
        })
        self.assertEqual(result.status_code, status.HTTP_201_CREATED)

    def test_book_delete(self):
        result = self.client.delete(book_detail_url(self.book.pk))
        self.assertEqual(result.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(result.data)

    def test_inventory_key_instead_id(self):
        result = self.client.get(book_detail_url(self.book.pk))
        self.assertNotIn("id", result.data.keys())
        self.assertIn("inventory", result.data.keys())

    def test_daily_fee_is_decimal(self):
        serializer = BookSerializer(self.book)
        self.assertEqual(type(serializer.fields["daily_fee"]), DecimalField)
        self.assertEqual(type(self.book.daily_fee), Decimal)
