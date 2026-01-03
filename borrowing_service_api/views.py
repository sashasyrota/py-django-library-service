from rest_framework import mixins
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication

from borrowing_service_api.models import Borrowing
from borrowing_service_api.serializers import BorrowingSerializer, BorrowingReadSerializer, BorrowingCreateSerializer


class BorrowingViewSet(ModelViewSet):
    queryset = Borrowing.objects.all()
    authentication_classes = [JWTAuthentication,]
    permission_classes = [IsAuthenticated,]

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return BorrowingReadSerializer
        elif self.action == "create":
            return BorrowingCreateSerializer
        return BorrowingSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = Borrowing.objects.all()
        query_params_request = self.request.query_params
        query_is_active = query_params_request.get("is_active")
        query_user_id = query_params_request.get("user_id")
        if query_is_active:
            queryset = queryset.filter(actual_return_date=None)
        if not user.is_staff:
            return queryset.filter(user=user)
        if query_user_id:
            return queryset.filter(user__id=query_user_id)
        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)