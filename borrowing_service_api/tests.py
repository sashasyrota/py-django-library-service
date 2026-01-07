from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from books_service_api.models import Book
from books_service_api.tests import sample_book
from borrowing_service_api.models import Borrowing
from borrowing_service_api.serializers import (
    BorrowingReadSerializer,
    BorrowingReturnSerializer
)
from users_service_api.tests import sample_user

BORROWING_LIST_URL = reverse("borrowing_service_api:borrowing-list")


def borrowing_detail_url(pk: int):
    return reverse("borrowing_service_api:borrowing-detail", args={pk})


def sample_borrowing(
        user: get_user_model(),
        book: Book,
        borrowing_date: date | None = None,
        expected_return_date: date = date(2026, 6, 3),
        actual_return_date: date | None = date(2026, 6, 3),
):
    return Borrowing.objects.create(
        borrowing_date=borrowing_date,
        expected_return_date=expected_return_date,
        actual_return_date=actual_return_date,
        book=book,
        user=user
    )


class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.book = sample_book()
        self.user = sample_user()
        self.borrowing = sample_borrowing(book=self.book, user=self.user)
        self.borrowings = Borrowing.objects.all()

    def test_borrowing_list_authorized_required(self):
        result = self.client.get(BORROWING_LIST_URL)
        self.assertEqual(result.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_borrowing_retrieve_authorized_required(self):
        result = self.client.get(borrowing_detail_url(self.borrowing.pk))
        self.assertEqual(result.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_borrowing_create_authorized_required(self):
        create_data = {
            "user": self.user.pk,
            "book": self.book.pk,
            "expected_return_date": date(2026, 7, 4),
            "actual_return_date": date(2026, 7, 4)
        }
        result = self.client.post(BORROWING_LIST_URL, data=create_data)
        self.assertEqual(result.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_borrowing_delete_authorized_required(self):
        result = self.client.delete(borrowing_detail_url(self.borrowing.pk))
        self.assertEqual(result.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client = APIClient()
        self.book = sample_book()
        self.user = sample_user()
        self.user1 = sample_user(email="test1@test.test")
        self.borrowing = sample_borrowing(book=self.book, user=self.user)
        self.borrowing1 = sample_borrowing(
            book=self.book, user=self.user1, actual_return_date=None
        )
        self.borrowings = Borrowing.objects.all()
        self.client.force_authenticate(user=self.user)

    def test_non_admin_see_only_their_borrowings(self):
        result = self.client.get(BORROWING_LIST_URL)
        serializer = BorrowingReadSerializer(
            self.borrowings.filter(user=self.user), many=True
        )
        self.assertEqual(result.data, serializer.data)

    def test_borrowing_create(self):
        create_data = {
            "user": self.user.pk,
            "book": self.book.pk,
            "expected_return_date": date(2026, 7, 4),
            "actual_return_date": date(2026, 7, 4)
        }
        result = self.client.post(BORROWING_LIST_URL, data=create_data)
        self.assertEqual(result.status_code, status.HTTP_201_CREATED)

    def test_borrowing_retrieve(self):
        result = self.client.get(borrowing_detail_url(self.borrowing.pk))
        self.assertEqual(result.status_code, status.HTTP_200_OK)

    def test_borrowing_delete_authorized_required(self):
        result = self.client.delete(borrowing_detail_url(self.borrowing.pk))
        self.assertEqual(result.status_code, status.HTTP_204_NO_CONTENT)

    def test_detailed_book_info_borrowing_list(self):
        result = self.client.get(borrowing_detail_url(self.borrowing.pk))
        book = self.borrowing.book
        book_info_str = (f"{book.id}: {book.title}: {book.author}, "
                         f"cover: {book.cover}, daily_fee: {book.daily_fee}, "
                         f"inventory: {book.inventory}")
        self.assertEqual(result.data["book"], book_info_str)

    def test_is_active_query_param(self):
        sample_borrowing(
            book=self.book,
            user=self.user,
            actual_return_date=None,
            expected_return_date=date(2026, 6, 5)
        )
        result = self.client.get(
            BORROWING_LIST_URL,
            query_params={"is_active": "True"}
        )
        serializer = BorrowingReadSerializer(
            Borrowing.objects.filter(
                actual_return_date=None,
                user=self.user
            ),
            many=True
        )
        self.assertEqual(result.data, serializer.data)

    def test_borrowing_return_only_once(self):
        data = {"actual_return_date": "2025-12-12"}
        another_data = {"actual_return_date": "2025-12-13"}
        borrowing = sample_borrowing(
            book=self.book,
            user=self.user,
            actual_return_date=None
        )
        url = f"{borrowing_detail_url(borrowing.pk)}return_borrowing/"
        result1 = self.client.patch(url, data=data)
        borrowing = Borrowing.objects.get(pk=borrowing.pk)
        serializer = BorrowingReturnSerializer(borrowing)
        result2 = self.client.patch(url, data=another_data)
        self.assertEqual(result1.status_code, status.HTTP_200_OK)
        self.assertEqual(
            serializer.data["actual_return_date"],
            data["actual_return_date"]
        )
        self.assertEqual(result2.status_code, status.HTTP_400_BAD_REQUEST)

    def test_after_return_inventory_added(self):
        data = {"actual_return_date": "2025-12-12"}
        borrowing = sample_borrowing(
            book=self.book,
            user=self.user,
            actual_return_date=None
        )
        url = f"{borrowing_detail_url(borrowing.pk)}return_borrowing/"
        inventory_before_return = borrowing.book.inventory
        self.client.patch(url, data=data)
        borrowing = Borrowing.objects.get(pk=borrowing.pk)
        inventory_after_return = borrowing.book.inventory
        self.assertEqual(inventory_after_return, inventory_before_return + 1)


class IsStaffTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client = APIClient()
        self.book = sample_book()
        self.user = sample_user()
        self.user.is_staff = True
        self.user1 = sample_user(email="test1@test.test")
        self.borrowing = sample_borrowing(
            book=self.book,
            user=self.user
        )
        self.borrowing1 = sample_borrowing(
            book=self.book,
            user=self.user1,
            actual_return_date=None
        )
        self.borrowings = Borrowing.objects.all()
        self.client.force_authenticate(user=self.user)

    def test_admin_see_all_borrowings(self):
        result = self.client.get(BORROWING_LIST_URL)
        serializer = BorrowingReadSerializer(
            self.borrowings, many=True
        )
        self.assertEqual(result.data, serializer.data)

    def test_filtering_by_user_id(self):
        result = self.client.get(
            BORROWING_LIST_URL,
            query_params={"user_id": self.user1.pk}
        )
        serializer = BorrowingReadSerializer(
            self.borrowings.filter(
                user=self.user1
            ), many=True
        )
        self.assertEqual(result.data, serializer.data)
