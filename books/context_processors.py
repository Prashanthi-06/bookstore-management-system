from .models import Cart


def cart_context(request):
    """Makes the cart item count available on every page (for the navbar badge)."""
    count = 0
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            count = cart.get_item_count()
    return {'nav_cart_count': count}
