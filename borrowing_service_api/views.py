from logging import raiseExceptions

from rest_framework import mixins, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication

from borrowing_service_api.models import Borrowing
from borrowing_service_api.serializers import (BorrowingSerializer, BorrowingReadSerializer, BorrowingCreateSerializer,
                                               BorrowingReturnSerializer)


class BorrowingViewSet(ModelViewSet):
    queryset = Borrowing.objects.all()
    authentication_classes = [JWTAuthentication,]
    permission_classes = [IsAuthenticated,]

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return BorrowingReadSerializer
        elif self.action == "create":
            return BorrowingCreateSerializer
        elif self.action == "return_borrowing":
            return BorrowingReturnSerializer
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

    @action(detail=True, methods=["PATCH"])
    def return_borrowing(self, request, pk=None):
        borrowing = self.get_object()
        request_data = request.data
        serializer = self.get_serializer(instance=borrowing, data=request_data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
