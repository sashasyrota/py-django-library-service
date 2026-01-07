from rest_framework.routers import DefaultRouter

from borrowing_service_api.views import BorrowingViewSet

app_name = "borrowing_service_api"

router = DefaultRouter()

router.register("", BorrowingViewSet)

urlpatterns = router.urls
