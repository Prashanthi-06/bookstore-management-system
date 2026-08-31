from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Author, Book, Cart, CartItem, Genre, Order, Review, Wishlist


class ModelTests(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name='Test Author')
        self.genre = Genre.objects.create(name='Test Genre')
        self.book = Book.objects.create(
            title='Test Book',
            author=self.author,
            genre=self.genre,
            isbn='1111111111111',
            description='A book for testing.',
            price=Decimal('500.00'),
            discount_price=Decimal('400.00'),
            stock=10,
        )

    def test_slug_auto_generated(self):
        self.assertEqual(self.book.slug, 'test-book')

    def test_discount_helpers(self):
        self.assertTrue(self.book.has_discount())
        self.assertEqual(self.book.get_display_price(), Decimal('400.00'))
        self.assertEqual(self.book.discount_percent(), 20)

    def test_stock_helpers(self):
        self.assertTrue(self.book.is_in_stock())
        self.book.stock = 3
        self.book.save()
        self.assertTrue(self.book.is_low_stock())

    def test_review_updates_book_rating(self):
        user = User.objects.create_user(username='reviewer', password='pass12345')
        Review.objects.create(book=self.book, user=user, rating=4, comment='Pretty good.')
        self.book.refresh_from_db()
        self.assertEqual(self.book.total_reviews, 1)
        self.assertEqual(self.book.average_rating, Decimal('4.00'))

    def test_cart_total(self):
        user = User.objects.create_user(username='shopper', password='pass12345')
        cart = Cart.objects.create(user=user)
        CartItem.objects.create(cart=cart, book=self.book, quantity=2)
        self.assertEqual(cart.get_total(), Decimal('800.00'))
        self.assertEqual(cart.get_item_count(), 2)


class ViewTests(TestCase):
    def setUp(self):
        self.author = Author.objects.create(name='Test Author')
        self.genre = Genre.objects.create(name='Test Genre')
        self.book = Book.objects.create(
            title='Viewable Book',
            author=self.author,
            genre=self.genre,
            isbn='2222222222222',
            description='Another test book.',
            price=Decimal('300.00'),
            stock=5,
        )
        self.user = User.objects.create_user(username='buyer', password='pass12345')

    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_book_list_page_loads(self):
        response = self.client.get(reverse('book_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Viewable Book')

    def test_book_list_search(self):
        response = self.client.get(reverse('book_list'), {'q': 'Viewable'})
        self.assertContains(response, 'Viewable Book')
        response = self.client.get(reverse('book_list'), {'q': 'Nonexistent'})
        self.assertNotContains(response, 'Viewable Book')

    def test_book_detail_page_loads(self):
        response = self.client.get(reverse('book_detail', args=[self.book.slug]))
        self.assertEqual(response.status_code, 200)

    def test_cart_requires_login(self):
        response = self.client.get(reverse('cart'))
        self.assertEqual(response.status_code, 302)  # redirected to login

    def test_add_to_cart_and_checkout_flow(self):
        self.client.login(username='buyer', password='pass12345')

        self.client.post(reverse('cart_add', args=[self.book.slug]))
        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.get_item_count(), 1)

        response = self.client.post(reverse('checkout'), {
            'shipping_name': 'Buyer Test',
            'shipping_phone': '9999999999',
            'shipping_address': '123 Test Street',
            'shipping_city': 'Testville',
            'shipping_state': 'Test State',
            'shipping_pincode': '500001',
            'payment_method': 'cod',
            'notes': '',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 1)

        self.book.refresh_from_db()
        self.assertEqual(self.book.stock, 4)  # stock decremented
        self.assertEqual(cart.items.count(), 0)  # cart cleared

    def test_wishlist_toggle(self):
        self.client.login(username='buyer', password='pass12345')
        url = reverse('wishlist_toggle', args=[self.book.slug])
        self.client.post(url)
        self.assertTrue(Wishlist.objects.filter(user=self.user, book=self.book).exists())
        self.client.post(url)
        self.assertFalse(Wishlist.objects.filter(user=self.user, book=self.book).exists())

    def test_review_requires_login(self):
        response = self.client.post(reverse('add_review', args=[self.book.slug]), {
            'rating': 5, 'comment': 'Great read!'
        })
        self.assertEqual(response.status_code, 302)
