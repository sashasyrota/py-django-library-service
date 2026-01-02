from rest_framework import mixins
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication

from borrowing_service_api.models import Borrowing
from borrowing_service_api.serializers import BorrowingSerializer, BorrowingReadSerializer


class BorrowingViewSet(ModelViewSet):
    queryset = Borrowing.objects.all()
    # authentication_classes = [JWTAuthentication,]

    def get_serializer_class(self):
        if self.action == "list":
            return BorrowingReadSerializer
        return BorrowingSerializer