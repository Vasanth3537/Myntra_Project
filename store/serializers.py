from rest_framework import serializers
from django.contrib.auth.models import User
from .models import *


# ============================
# AUTH
# ============================

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password']
        )


# ============================
# BASIC SERIALIZERS
# ============================

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image']


class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ['id', 'size', 'color', 'stock']


# ============================
# PRODUCT SERIALIZER
# ============================

class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    variants = VariantSerializer(many=True, read_only=True)
    image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'price',
            'brand', 'category',
            'images', 'variants', 'image'
        ]

    def get_image(self, obj):
        first = obj.images.first()
        if first and first.image:
            return first.image.url
        return None


# ============================
# CART SERIALIZER (WORKS WITH YOUR cart.html)
# ============================

class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'quantity']

    def get_product(self, obj):
        product = obj.variant.product
        first_image = product.images.first()

        return {
            "id": product.id,
            "name": product.name,
            "price": str(product.price),
            "image": first_image.image.url if first_image else None
        }


# ============================
# WISHLIST SERIALIZER
# ============================

class WishlistItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = WishlistItem
        fields = ['id', 'product']


# ============================
# ADDRESS SERIALIZER
# ============================

class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            'id', 'full_name', 'phone',
            'address_line', 'city',
            'state', 'pincode'
        ]
        read_only_fields = ['user']


# ============================
# ORDER SERIALIZERS (FIXED)
# ============================

class OrderItemSerializer(serializers.ModelSerializer):
    product = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['quantity', 'price', 'product']

    def get_product(self, obj):
        product = obj.variant.product
        return {
            "id": product.id,
            "name": product.name
        }

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'status', 'total', 'items', 'created_at']

