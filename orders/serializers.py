from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers
from .models import Category, MenuItem, Order, OrderItem, Restaurant

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = "__all__"
        read_only_fields = ["created_at"]

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]

class MenuItemSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    class Meta:
        model = MenuItem
        fields = ["id", "restaurant", "restaurant_name", "category", "category_name", "name", "description", "price", "is_available", "created_at"]
        read_only_fields = ["created_at"]

class OrderItemInputSerializer(serializers.Serializer):
    menu_item = serializers.PrimaryKeyRelatedField(queryset=MenuItem.objects.all())
    quantity = serializers.IntegerField(min_value=1)

class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(source="menu_item.name", read_only=True)
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    class Meta:
        model = OrderItem
        fields = ["id", "menu_item", "menu_item_name", "quantity", "unit_price", "subtotal"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    order_items = OrderItemInputSerializer(many=True, write_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)
    customer_username = serializers.CharField(source="customer.username", read_only=True)
    class Meta:
        model = Order
        fields = ["id", "customer", "customer_username", "restaurant", "restaurant_name", "delivery_address", "status", "total_amount", "items", "order_items", "created_at", "updated_at"]
        read_only_fields = ["customer", "total_amount", "created_at", "updated_at"]

    def validate(self, attrs):
        items = attrs.get("order_items", [])
        if not items:
            raise serializers.ValidationError({"order_items": "Add at least one menu item."})
        restaurant = attrs["restaurant"]
        for entry in items:
            item = entry["menu_item"]
            if item.restaurant_id != restaurant.id:
                raise serializers.ValidationError("All menu items must belong to the selected restaurant.")
            if not item.is_available:
                raise serializers.ValidationError(f"{item.name} is currently unavailable.")
        if not restaurant.is_open:
            raise serializers.ValidationError("This restaurant is currently closed.")
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        item_data = validated_data.pop("order_items")
        order = Order.objects.create(customer=self.context["request"].user, **validated_data)
        total = 0
        for entry in item_data:
            menu_item = entry["menu_item"]
            quantity = entry["quantity"]
            OrderItem.objects.create(order=order, menu_item=menu_item, quantity=quantity, unit_price=menu_item.price)
            total += menu_item.price * quantity
        order.total_amount = total
        order.save(update_fields=["total_amount", "updated_at"])
        return order
