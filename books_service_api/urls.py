from rest_framework.routers import DefaultRouter

from books_service_api.views import BookViewSet

app_name = "books_service_api"


router = DefaultRouter()

router.register("books", BookViewSet)

urlpatterns = router.urls