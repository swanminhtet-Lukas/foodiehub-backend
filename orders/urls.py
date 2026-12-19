from rest_framework.routers import DefaultRouter
from django.urls import include, path
from .views import CategoryViewSet, MenuItemViewSet, OrderViewSet, RegisterView, RestaurantViewSet

router = DefaultRouter()
router.register("restaurants", RestaurantViewSet)
router.register("categories", CategoryViewSet)
router.register("menu-items", MenuItemViewSet)
router.register("orders", OrderViewSet, basename="order")

urlpatterns = [path("register/", RegisterView.as_view(), name="register"), path("", include(router.urls))]
