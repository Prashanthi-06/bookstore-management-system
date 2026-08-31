from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView

from .forms import BookSearchForm, CheckoutForm, ReviewForm
from .models import Book, Cart, CartItem, Genre, Order, OrderItem, Wishlist


# ---------------------------------------------------------------------------
# Catalog
# ---------------------------------------------------------------------------

def home(request):
    featured_books = Book.objects.filter(is_active=True, is_featured=True)[:8]
    bestsellers = Book.objects.filter(is_active=True, is_bestseller=True)[:8]
    new_arrivals = Book.objects.filter(is_active=True).order_by('-created_at')[:8]
    genres = Genre.objects.all()[:10]

    context = {
        'featured_books': featured_books,
        'bestsellers': bestsellers,
        'new_arrivals': new_arrivals,
        'genres': genres,
    }

    return render(request, 'books/home.html', context)


class BookListView(ListView):
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        queryset = Book.objects.filter(
            is_active=True
        ).select_related('author', 'genre')

        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(author__name__icontains=query)
            )

        genre_slug = self.request.GET.get('genre')
        if genre_slug:
            queryset = queryset.filter(genre__slug=genre_slug)

        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        sort = self.request.GET.get('sort')

        sort_map = {
            'price_low': 'price',
            'price_high': '-price',
            'rating': '-average_rating',
            'newest': '-created_at',
        }

        queryset = queryset.order_by(
            sort_map.get(sort, '-created_at')
        )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['genres'] = Genre.objects.all()
        context['search_form'] = BookSearchForm(
            self.request.GET or None
        )
        context['current_genre'] = self.request.GET.get('genre', '')
        context['current_sort'] = self.request.GET.get('sort', '')
        context['query'] = self.request.GET.get('q', '')

        return context


class BookDetailView(DetailView):
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'

    slug_field = 'slug'
    slug_url_kwarg = 'slug'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        book = self.object

        context['reviews'] = book.reviews.select_related('user')
        context['review_form'] = ReviewForm()

        context['related_books'] = Book.objects.filter(
            genre=book.genre,
            is_active=True
        ).exclude(pk=book.pk)[:4]

        if self.request.user.is_authenticated:
            context['user_has_reviewed'] = (
                book.reviews.filter(
                    user=self.request.user
                ).exists()
            )

            context['in_wishlist'] = Wishlist.objects.filter(
                user=self.request.user,
                book=book
            ).exists()

        return context


@login_required
def add_review(request, slug):
    book = get_object_or_404(Book, slug=slug)

    if request.method == 'POST':

        if book.reviews.filter(user=request.user).exists():
            messages.warning(
                request,
                "You've already reviewed this book."
            )

            return redirect(
                'book_detail',
                slug=slug
            )

        form = ReviewForm(request.POST)

        if form.is_valid():

            review = form.save(commit=False)
            review.book = book
            review.user = request.user
            review.save()

            messages.success(
                request,
                'Thank you for your review!'
            )

        else:
            messages.error(
                request,
                'Please correct the errors in your review.'
            )

    return redirect(
        'book_detail',
        slug=slug
    )


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------

def _get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@login_required
def cart_view(request):
    cart = _get_or_create_cart(request.user)

    items = cart.items.select_related(
        'book'
    ).all()

    return render(
        request,
        'books/cart.html',
        {
            'cart': cart,
            'items': items
        }
    )


@login_required
def cart_add(request, slug):
    book = get_object_or_404(
        Book,
        slug=slug,
        is_active=True
    )

    cart = _get_or_create_cart(request.user)

    if not book.is_in_stock():
        messages.error(
            request,
            f'"{book.title}" is currently out of stock.'
        )

        return redirect(
            'book_detail',
            slug=slug
        )

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        book=book,
        defaults={'quantity': 1}
    )

    if not created:

        if item.quantity + 1 > book.stock:

            messages.warning(
                request,
                f'Only {book.stock} copies of '
                f'"{book.title}" available.'
            )

        else:
            item.quantity += 1
            item.save()

    messages.success(
        request,
        f'"{book.title}" added to your cart.'
    )

    return redirect(
        request.META.get(
            'HTTP_REFERER',
            'book_list'
        )
    )


@login_required
def cart_update(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    if request.method == 'POST':

        try:
            quantity = int(
                request.POST.get(
                    'quantity',
                    1
                )
            )

        except ValueError:
            quantity = 1

        if quantity <= 0:

            item.delete()

            messages.info(
                request,
                'Item removed from cart.'
            )

        else:

            if item.book.stock:
                quantity = min(
                    quantity,
                    item.book.stock
                )

            item.quantity = quantity
            item.save()

            messages.success(
                request,
                'Cart updated.'
            )

    return redirect('cart')


@login_required
def cart_remove(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    item.delete()

    messages.info(
        request,
        'Item removed from cart.'
    )

    return redirect('cart')


# ---------------------------------------------------------------------------
# Checkout & Orders
# ---------------------------------------------------------------------------

@login_required
def checkout(request):

    cart = _get_or_create_cart(
        request.user
    )

    items = list(
        cart.items.select_related(
            'book'
        ).all()
    )

    if not items:

        messages.warning(
            request,
            'Your cart is empty.'
        )

        return redirect(
            'book_list'
        )

    for item in items:

        if item.quantity > item.book.stock:

            messages.error(
                request,
                f'Only {item.book.stock} copies of '
                f'"{item.book.title}" are left in stock. '
                f'Please update your cart.'
            )

            return redirect('cart')

    if request.method == 'POST':

        form = CheckoutForm(
            request.POST
        )

        if form.is_valid():

            with transaction.atomic():

                order = form.save(
                    commit=False
                )

                order.user = request.user
                order.total_amount = cart.get_total()

                order.save()

                for item in items:

                    OrderItem.objects.create(
                        order=order,
                        book=item.book,
                        book_title=item.book.title,
                        quantity=item.quantity,
                        price=item.book.get_display_price(),
                    )

                    item.book.stock -= item.quantity

                    item.book.save(
                        update_fields=['stock']
                    )

                cart.items.all().delete()

            messages.success(
                request,
                f'Order {order.order_id} placed successfully!'
            )

            return redirect(
                'order_success',
                order_id=order.order_id
            )

    else:

        form = CheckoutForm()

    return render(
        request,
        'books/checkout.html',
        {
            'form': form,
            'cart': cart,
            'items': items,
        }
    )


@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        order_id=order_id,
        user=request.user
    )

    return render(
        request,
        'books/order_success.html',
        {
            'order': order
        }
    )


@login_required
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related('items')

    return render(
        request,
        'books/order_history.html',
        {
            'orders': orders
        }
    )


@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        order_id=order_id,
        user=request.user
    )

    return render(
        request,
        'books/order_detail.html',
        {
            'order': order
        }
    )


# ---------------------------------------------------------------------------
# Cancel Order
# ---------------------------------------------------------------------------

@login_required
def cancel_order(request, order_id):

    order = get_object_or_404(
        Order,
        order_id=order_id,
        user=request.user
    )

    if request.method == 'POST':

        if order.order_status in ['pending', 'processing']:

            with transaction.atomic():

                for item in order.items.select_related('book'):

                    if item.book:
                        item.book.stock += item.quantity
                        item.book.save(
                            update_fields=['stock']
                        )

                order.order_status = 'cancelled'
                order.save(
                    update_fields=[
                        'order_status',
                        'updated_at'
                    ]
                )

            messages.success(
                request,
                f'Order {order.order_id} has been cancelled successfully.'
            )

        elif order.order_status == 'cancelled':

            messages.info(
                request,
                'This order is already cancelled.'
            )

        else:

            messages.error(
                request,
                'This order can no longer be cancelled.'
            )

    return redirect(
        'order_detail',
        order_id=order.order_id
    )


# ---------------------------------------------------------------------------
# Wishlist
# ---------------------------------------------------------------------------

@login_required
def wishlist_view(request):

    items = Wishlist.objects.filter(
        user=request.user
    ).select_related('book')

    return render(
        request,
        'books/wishlist.html',
        {
            'items': items
        }
    )


@login_required
def wishlist_toggle(request, slug):

    book = get_object_or_404(
        Book,
        slug=slug
    )

    item, created = Wishlist.objects.get_or_create(
        user=request.user,
        book=book
    )

    if not created:

        item.delete()

        messages.info(
            request,
            f'"{book.title}" removed from your wishlist.'
        )

    else:

        messages.success(
            request,
            f'"{book.title}" added to your wishlist.'
        )

    return redirect(
        request.META.get(
            'HTTP_REFERER',
            'book_detail'
        )
    )