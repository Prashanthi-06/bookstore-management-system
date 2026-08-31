from django.urls import path

from . import views


urlpatterns = [
    path('', views.home, name='home'),

    path(
        'books/',
        views.BookListView.as_view(),
        name='book_list'
    ),

    path(
        'books/<slug:slug>/',
        views.BookDetailView.as_view(),
        name='book_detail'
    ),

    path(
        'books/<slug:slug>/review/',
        views.add_review,
        name='add_review'
    ),

    path(
        'books/<slug:slug>/wishlist-toggle/',
        views.wishlist_toggle,
        name='wishlist_toggle'
    ),

    path(
        'cart/',
        views.cart_view,
        name='cart'
    ),

    path(
        'cart/add/<slug:slug>/',
        views.cart_add,
        name='cart_add'
    ),

    path(
        'cart/update/<int:item_id>/',
        views.cart_update,
        name='cart_update'
    ),

    path(
        'cart/remove/<int:item_id>/',
        views.cart_remove,
        name='cart_remove'
    ),

    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),

    path(
        'order/success/<str:order_id>/',
        views.order_success,
        name='order_success'
    ),

    path(
        'orders/',
        views.order_history,
        name='order_history'
    ),

    path(
        'orders/<str:order_id>/',
        views.order_detail,
        name='order_detail'
    ),

    path(
        'orders/<str:order_id>/cancel/',
        views.cancel_order,
        name='cancel_order'
    ),

    path(
        'wishlist/',
        views.wishlist_view,
        name='wishlist'
    ),
]