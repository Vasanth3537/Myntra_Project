from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.conf import settings

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import *
from .serializers import *

import razorpay

import random
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import User

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from twilio.rest import Client 

from .models import OTP



# =========================================================
# RAZORPAY CLIENT
# =========================================================

client = razorpay.Client(auth=(
    settings.RAZORPAY_KEY_ID,
    settings.RAZORPAY_KEY_SECRET
))


# =========================================================
# FRONTEND PAGES
# =========================================================

def home_page(request):
    return render(request, "store/home.html")

def login_page(request):
    return render(request, "store/login.html")

def cart_page(request):
    return render(request, "store/cart.html")

def wishlist_page(request):
    return render(request, "store/wishlist.html")

def orders_page(request):
    return render(request, "store/orders.html")

def checkout_page(request):
    return render(request, "store/checkout.html")

def payment_page(request):
    return render(request, "store/payment.html")

def product_detail_page(request, pk):
    return render(request, "store/product_detail.html")

def invoice_page(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "store/invoice.html", {"order": order})


# =========================================================
# PRODUCTS
# =========================================================

def products_page(request):
    products = Product.objects.all()

    q = request.GET.get("q")
    category = request.GET.get("category")
    brand = request.GET.get("brand")

    if q:
        products = products.filter(name__icontains=q)

    if category:
        products = products.filter(category__name=category)

    if brand:
        products = products.filter(brand__name=brand)

    paginator = Paginator(products, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "store/products.html", {
        "page_obj": page_obj,
        "categories": Category.objects.all(),
        "brands": Brand.objects.all(),
    })


def category_page(request, category):
    products = Product.objects.filter(category__name__iexact=category)

    paginator = Paginator(products, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "store/products.html", {
        "page_obj": page_obj,
        "category": category
    })


# =========================================================
# AUTH
# =========================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "User created"})
    return Response(serializer.errors, status=400)


# =========================================================
# PRODUCT APIs
# =========================================================

@api_view(['GET'])
def product_list(request):
    products = Product.objects.all()
    return Response(ProductSerializer(products, many=True).data)

@api_view(['GET'])
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return Response(ProductSerializer(product).data)


# =========================================================
# CART APIs
# =========================================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_cart(request):
    variant_id = request.data.get('variant_id')
    quantity = int(request.data.get('quantity', 1))

    if not variant_id:
        return Response({"error": "Variant required"}, status=400)

    cart, _ = Cart.objects.get_or_create(user=request.user)
    variant = get_object_or_404(ProductVariant, id=variant_id)

    item, created = CartItem.objects.get_or_create(cart=cart, variant=variant)
    if not created:
        item.quantity += quantity
    item.save()

    return Response({"message": "Added to cart"})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def view_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = CartItem.objects.filter(cart=cart)
    return Response(CartItemSerializer(items, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_cart(request):
    item_id = request.data.get('item_id')
    quantity = int(request.data.get('quantity', 1))

    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.quantity = quantity
    item.save()

    return Response({"message": "Cart updated"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_from_cart(request):
    item_id = request.data.get('item_id')
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return Response({"message": "Item removed"})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cart_count(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return Response({"count": CartItem.objects.filter(cart=cart).count()})


# =========================================================
# WISHLIST APIs
# =========================================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_wishlist(request):
    product_id = request.data.get('product_id')

    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    product = get_object_or_404(Product, id=product_id)

    WishlistItem.objects.get_or_create(wishlist=wishlist, product=product)
    return Response({"message": "Added to wishlist"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_from_wishlist(request):
    product_id = request.data.get('product_id')

    wishlist = get_object_or_404(Wishlist, user=request.user)
    item = get_object_or_404(WishlistItem, wishlist=wishlist, product_id=product_id)
    item.delete()

    return Response({"message": "Removed from wishlist"})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def wishlist_list(request):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    items = WishlistItem.objects.filter(wishlist=wishlist)
    return Response(WishlistItemSerializer(items, many=True).data)


# =========================================================
# ADDRESS APIs
# =========================================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_address(request):
    serializer = AddressSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response({"message": "Address added"})
    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_addresses(request):
    addresses = Address.objects.filter(user=request.user)

    data = [{
        "id": a.id,
        "full_name": a.full_name,
        "phone": a.phone,
        "address_line": a.address_line,
        "city": a.city,
        "state": a.state,
        "pincode": a.pincode
    } for a in addresses]

    return Response(data)


# =========================================================
# ORDERS
# =========================================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-id")
    return Response(OrderSerializer(orders, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_order(request):
    order_id = request.data.get("order_id")
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status == "Placed":
        order.status = "Cancelled"
        order.save()

    return Response({"message": "Order cancelled"})


# =========================================================
# PAYMENTS + ORDER FLOW
# =========================================================

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def place_order(request):
    user = request.user
    address_id = request.data.get("address_id")
    payment_method = request.data.get("payment_method", "COD")

    address = get_object_or_404(Address, id=address_id, user=user)
    cart = get_object_or_404(Cart, user=user)
    items = CartItem.objects.filter(cart=cart)

    if not items.exists():
        return Response({"error": "Cart empty"}, status=400)

    # For online → handled separately
    if payment_method == "ONLINE":
        return Response({"success": True})

    total = sum(item.variant.product.price * item.quantity for item in items)

    order = Order.objects.create(
        user=user,
        address=address,
        total=total,
        payment_method="COD",
        status="Placed"
    )

    for item in items:
        OrderItem.objects.create(
            order=order,
            variant=item.variant,
            quantity=item.quantity,
            price=item.variant.product.price
        )

    items.delete()

    return Response({"success": True, "order_id": order.id})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_razorpay_order(request):
    user = request.user
    address_id = request.data.get("address_id")

    cart = get_object_or_404(Cart, user=user)
    items = CartItem.objects.filter(cart=cart)

    total = sum(item.variant.product.price * item.quantity for item in items)

    razorpay_order = client.order.create({
        "amount": int(total * 100),
        "currency": "INR",
        "payment_capture": 1
    })

    return Response({
        "key": settings.RAZORPAY_KEY_ID,
        "amount": razorpay_order["amount"],
        "razorpay_order_id": razorpay_order["id"]
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def verify_payment(request):
    user = request.user

    razorpay_order_id = request.data.get("razorpay_order_id")
    razorpay_payment_id = request.data.get("razorpay_payment_id")
    razorpay_signature = request.data.get("razorpay_signature")
    address_id = request.data.get("address_id")

    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_signature": razorpay_signature
        })
    except:
        return Response({"error": "Payment verification failed"}, status=400)

    address = get_object_or_404(Address, id=address_id, user=user)
    cart = get_object_or_404(Cart, user=user)
    items = CartItem.objects.filter(cart=cart)

    total = sum(item.variant.product.price * item.quantity for item in items)

    order = Order.objects.create(
        user=user,
        address=address,
        total=total,
        payment_method="ONLINE",
        status="Placed"
    )

    for item in items:
        OrderItem.objects.create(
            order=order,
            variant=item.variant,
            quantity=item.quantity,
            price=item.variant.product.price
        )

    items.delete()

    return Response({"success": True, "order_id": order.id})


@api_view(["POST"])
def send_otp(request):

    mobile = request.data.get("mobile")

    if not mobile:
        return Response({"error": "Mobile required"})

    otp_code = str(random.randint(100000, 999999))

    OTP.objects.create(
        mobile=mobile,
        code=otp_code
    )

    # For testing (console)
    print("OTP:", otp_code)

    return Response({"message": "OTP sent"})

@api_view(["POST"])
def verify_otp(request):

    mobile = request.data.get("mobile")
    otp = request.data.get("otp")

    record = OTP.objects.filter(
        mobile=mobile,
        code=otp
    ).last()

    if not record:
        return Response({"error": "Invalid OTP"})

    # expire after 5 mins
    if timezone.now() - record.created_at > timedelta(minutes=5):
        return Response({"error": "OTP expired"})

    # create user if not exists
    user, created = User.objects.get_or_create(
        username=mobile
    )

    refresh = RefreshToken.for_user(user)

    return Response({
        "access": str(refresh.access_token)
    })

