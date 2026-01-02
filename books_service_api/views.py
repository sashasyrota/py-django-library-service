from django.shortcuts import render
from rest_framework import viewsets

from books_service_api.models import Book
from books_service_api.serializers import BookSerializer


class BookViewSet(viewsets.ModelViewSet):
    serializer_class = BookSerializer
    queryset = Book.objects.all()