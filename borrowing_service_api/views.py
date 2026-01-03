from rest_framework import mixins
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication

from borrowing_service_api.models import Borrowing
from borrowing_service_api.serializers import BorrowingSerializer, BorrowingReadSerializer, BorrowingCreateSerializer


class BorrowingViewSet(ModelViewSet):
    queryset = Borrowing.objects.all()
    authentication_classes = [JWTAuthentication,]

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return BorrowingReadSerializer
        elif self.action == "create":
            return BorrowingCreateSerializer
        return BorrowingSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)