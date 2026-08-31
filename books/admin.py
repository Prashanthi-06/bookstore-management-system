from django.contrib import admin

from .models import Author, Book, Cart, CartItem, Genre, Order, OrderItem, Review, Wishlist


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'birth_date', 'death_date', 'created_at')
    search_fields = ('name',)


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


class LowStockFilter(admin.SimpleListFilter):
    title = 'stock level'
    parameter_name = 'stock_level'

    def lookups(self, request, model_admin):
        return [('low', 'Low stock (≤5)'), ('out', 'Out of stock')]

    def queryset(self, request, queryset):
        if self.value() == 'low':
            return queryset.filter(stock__gt=0, stock__lte=5)
        if self.value() == 'out':
            return queryset.filter(stock=0)
        return queryset


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'author', 'genre', 'price', 'discount_price', 'stock',
        'average_rating', 'is_active', 'is_featured', 'is_bestseller',
    )
    list_filter = ('genre', 'is_active', 'is_featured', 'is_bestseller', LowStockFilter)
    search_fields = ('title', 'isbn', 'author__name')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('author', 'genre')
    list_editable = ('price', 'stock', 'is_active', 'is_featured', 'is_bestseller')
    readonly_fields = ('average_rating', 'total_reviews', 'created_at', 'updated_at')

    fieldsets = (
        ('Basic Info', {'fields': ('title', 'slug', 'author', 'genre', 'isbn', 'description', 'image')}),
        ('Pricing & Stock', {'fields': ('price', 'discount_price', 'stock', 'low_stock_threshold')}),
        ('Publication', {'fields': ('publisher', 'publication_date', 'pages')}),
        ('Flags', {'fields': ('is_active', 'is_featured', 'is_bestseller')}),
        ('Ratings (auto-calculated)', {'fields': ('average_rating', 'total_reviews')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


admin.site.site_header = 'Bookstore Admin'
Author._meta.verbose_name_plural = 'Authors'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('book__title', 'user__username', 'comment')


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_total', 'updated_at')
    inlines = [CartItemInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('book', 'book_title', 'quantity', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'user', 'total_amount', 'payment_status', 'order_status', 'created_at')
    list_filter = ('order_status', 'payment_status', 'payment_method')
    search_fields = ('order_id', 'user__username', 'shipping_phone')
    list_editable = ('order_status', 'payment_status')
    inlines = [OrderItemInline]
    readonly_fields = ('order_id', 'created_at', 'updated_at')


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'added_at')
    search_fields = ('user__username', 'book__title')
