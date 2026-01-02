from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from passlib.handlers.pbkdf2 import pbkdf2_sha256
from rest_framework import status
from rest_framework.test import APIClient

from users_service_api.serializers import UserSerializer
#
from passlib.hash import django_pbkdf2_sha256


USERS_LIST_URL = reverse("users_service_api:user-list")


def user_detail_url(pk: int):
    return reverse("users_service_api:user-detail", args={pk})


def sample_user(
        email: str = "test@test.test",
        first_name: str = "test",
        last_name: str = "test",
        password: str = "testtest"
):
    return get_user_model().objects.create_user(
        email=email,
        first_name=first_name,
        last_name=last_name,
        password=password
    )

class UnauthenticatedTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()
        self.users = get_user_model().objects.all()

    def test_user_list(self):
        result = self.client.get(USERS_LIST_URL)
        serializer = UserSerializer(self.users, many=True)
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        self.assertEqual(result.data, serializer.data)

    def test_user_retrieve(self):
        result = self.client.get(user_detail_url(self.user.pk))
        serializer = UserSerializer(self.user)
        self.assertEqual(result.status_code, status.HTTP_200_OK)
        self.assertEqual(result.data, serializer.data)

    def test_user_register(self):
        register_url = reverse("users_service_api:register")
        result = self.client.post(register_url, data={
            "email": "test1@test.test",
            "first_name": "test",
            "last_name": "test",
            "password": "testtest"
        })
        user = get_user_model().objects.get(email="test1@test.test")
        self.assertEqual(result.status_code, status.HTTP_201_CREATED)
        self.assertNotEqual(user.password, "testtest")

    def test_user_delete(self):
        result = self.client.delete(user_detail_url(self.user.pk))
        self.assertEqual(result.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(result.data)


    def test_email_field_instead_username(self):
        fields = UserSerializer(self.user).fields
        self.assertIn("email", fields)
        self.assertNotIn("username", fields)
