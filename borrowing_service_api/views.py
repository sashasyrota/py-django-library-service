from rest_framework import mixins
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication

from borrowing_service_api.models import Borrowing
from borrowing_service_api.serializers import BorrowingSerializer


class BorrowingViewSet(ModelViewSet):
    serializer_class = BorrowingSerializer
    queryset = Borrowing.objects.all()
    # authentication_classes = [JWTAuthentication,]