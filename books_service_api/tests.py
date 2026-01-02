from decimal import Decimal

from django.contrib.auth import get_user_model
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

    def test_book_retrieve_is_staff_required(self):
        result = self.client.get(book_detail_url(self.book.pk))
        serializer = BookSerializer(self.book)
        self.assertEqual(result.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_book_create_is_staff_required(self):
        result = self.client.post(BOOKS_LIST_URL, data={
            "title": "test_book",
            "author": "test_author",
            "cover": Book.HARD,
            "daily_fee": Decimal('0.55')
        })
        self.assertEqual(result.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_book_delete_is_staff_required(self):
        result = self.client.delete(book_detail_url(self.book.pk))
        self.assertEqual(result.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            email="test@test.test",
            first_name="test",
            last_name="test",
            password="testtest"
        )
        self.client.force_authenticate(user=self.user)
        self.book = sample_book()
        self.books = Book.objects.all()

    def test_daily_fee_is_decimal(self):
        serializer = BookSerializer(self.book)
        self.assertEqual(type(serializer.fields["daily_fee"]), DecimalField)
        self.assertEqual(type(self.book.daily_fee), Decimal)

    def test_book_retrieve(self):
        result = self.client.get(book_detail_url(self.book.pk))
        serializer = BookSerializer(self.book)
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        self.assertEqual(result.data, serializer.data)

    def test_book_create_is_staff_required(self):
        result = self.client.post(BOOKS_LIST_URL, data={
            "title": "test_book",
            "author": "test_author",
            "cover": Book.HARD,
            "daily_fee": Decimal('0.55')
        })
        self.assertEqual(result.status_code, status.HTTP_403_FORBIDDEN)

    def test_book_delete_is_staff_required(self):
        result = self.client.delete(book_detail_url(self.book.pk))
        self.assertEqual(result.status_code, status.HTTP_403_FORBIDDEN)


class IsStaffTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            email="test@test.test",
            first_name="test",
            last_name="test",
            password="testtest",
            is_staff=True
        )
        self.client.force_authenticate(user=self.user)
        self.book = sample_book()
        self.books = Book.objects.all()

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

    def test_book_update(self):
        sample_data = {
            "title": "test1_book",
            "author": "test1_author",
            "cover": Book.SOFT,
            "daily_fee": '0.60'
        }
        result = self.client.put(
            book_detail_url(self.book.pk),
            data=sample_data
        )
        for field in sample_data.keys():
            self.assertEqual(sample_data[field], result.data[field])
