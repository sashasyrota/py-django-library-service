from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, AllowAny

from books_service_api.models import Book
from books_service_api.permossions import IsAdminOrReadOnly
from books_service_api.serializers import BookSerializer

class BookViewSet(viewsets.ModelViewSet):
    serializer_class = BookSerializer
    queryset = Book.objects.all()

    def get_permissions(self):
        if self.action == "list":
            return [AllowAny(),]
        elif self.action == "retrieve":
            return [IsAuthenticated(),]
        return [IsAdminOrReadOnly(),]
