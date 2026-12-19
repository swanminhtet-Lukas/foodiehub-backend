from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .models import Category, MenuItem, Order, Restaurant
from .permissions import IsAdminOrReadOnly, IsOwnerOrAdmin
from .serializers import CategorySerializer, MenuItemSerializer, OrderSerializer, RegisterSerializer, RestaurantSerializer

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class RestaurantViewSet(viewsets.ModelViewSet):
    queryset = Restaurant.objects.all()
    serializer_class = RestaurantSerializer
    permission_classes = [IsAdminOrReadOnly]

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]

class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.select_related("restaurant", "category").all()
    serializer_class = MenuItemSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        restaurant_id = self.request.query_params.get("restaurant")
        category_id = self.request.query_params.get("category")
        available = self.request.query_params.get("available")
        if restaurant_id:
            queryset = queryset.filter(restaurant_id=restaurant_id)
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if available in {"true", "false"}:
            queryset = queryset.filter(is_available=(available == "true"))
        return queryset

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        queryset = Order.objects.select_related("customer", "restaurant").prefetch_related("items__menu_item")
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(customer=self.request.user)

    def perform_update(self, serializer):
        order = self.get_object()
        if not self.request.user.is_staff:
            allowed = {"pending": "cancelled"}
            new_status = serializer.validated_data.get("status")
            if new_status and allowed.get(order.status) != new_status:
                raise PermissionDenied("Customers can only cancel orders that are still pending.")
            if set(serializer.validated_data) - {"status"}:
                raise PermissionDenied("Customers cannot edit order details after placing an order.")
        serializer.save()

    @action(detail=False, methods=["get"], url_path="my-orders")
    def my_orders(self, request):
        orders = self.get_queryset().filter(customer=request.user)
        return Response(self.get_serializer(orders, many=True).data)
