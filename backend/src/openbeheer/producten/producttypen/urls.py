from rest_framework.routers import SimpleRouter

from .api.views import ProductTypeViewSet

app_name = "api:producten:producttypen"

router = SimpleRouter(use_regex_path=False)
router.register("", ProductTypeViewSet, basename="producttype")

urlpatterns = router.urls
