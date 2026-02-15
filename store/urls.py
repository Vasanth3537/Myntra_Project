from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView
from .views import *

urlpatterns = [

    # ================= FRONTEND =================
    path('', home_page, name="home"),
    path('products/', products_page, name="products"),

    path('men/', category_page, {'category': 'Men'}, name="men"),
    path('women/', category_page, {'category': 'Women'}, name="women"),
    path('kids/', category_page, {'category': 'Kids'}, name="kids"),
    path('beauty/', category_page, {'category': 'Beauty'}, name="beauty"),
    path('genz/', category_page, {'category': 'Genz'}, name="genz"),
    path('home-living/', category_page, {'category': 'Home'}, name="home_living"),

    path('login/', login_page, name="login"),
    path('cart/', cart_page, name="cart"),
    path('wishlist/', wishlist_page, name="wishlist"),
    path('orders/', orders_page, name="orders"),
    path('checkout/', checkout_page, name="checkout"),
    path('payment/', payment_page, name="payment"),

    path('product/<int:pk>/', product_detail_page, name="product-detail"),


    # ================= AUTH =================
    path('api/register/', register),
    path('api/login/', TokenObtainPairView.as_view()),


    # 🔥 NEW OTP ROUTES
    path('api/send-otp/', send_otp),
    path('api/verify-otp/', verify_otp),


    # ================= PRODUCTS =================
    path('api/products/', product_list),
    path('api/products/<int:pk>/', product_detail),


    # ================= CART =================
    path('api/cart/add/', add_to_cart),
    path('api/cart/view/', view_cart),
    path('api/cart/update/', update_cart),
    path('api/cart/remove/', remove_from_cart),
    path('api/cart-count/', cart_count),


    # ================= WISHLIST =================
    path('api/wishlist/', wishlist_list),
    path('api/wishlist/add/', add_to_wishlist),
    path('api/wishlist/remove/', remove_from_wishlist),
    


    # ================= ADDRESS =================
    path('api/addresses/', list_addresses),
    path('api/addresses/add/', add_address),


    # ================= ORDERS =================
    path('api/order/place/', place_order),
    path('api/orders/', my_orders),
    path('api/order/cancel/', cancel_order),


    # ================= PAYMENTS =================
    path("api/payment/create/", create_razorpay_order),
    path("api/payment/verify/", verify_payment),
]
