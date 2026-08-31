import random
from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand

from books.models import Author, Book, Genre

GENRES = [
    ('Fiction', 'Stories that never happened, but always feel true.'),
    ('Science Fiction', 'Tomorrow, imagined today.'),
    ('Fantasy', 'Worlds built from wonder and rule.'),
    ('Mystery & Thriller', 'Keep the porch light on.'),
    ('Romance', 'For the hopeless and the hopeful.'),
    ('Non-Fiction', 'True stories, well told.'),
    ('Biography', 'Lives worth reading twice.'),
    ('Self-Help', 'Small books, big changes.'),
    ('History', 'The past, footnoted and alive.'),
    ("Children's", 'For readers just getting started.'),
]

AUTHORS = [
    'Elena Marsh', 'Rohan Kapoor', 'Naomi Okafor', 'Tobias Lindqvist',
    'Priya Menon', 'Julian Cross', 'Ayesha Farooqi', 'Marcus Webb',
    'Ingrid Solberg', 'Devon Cole', 'Sana Iqbal', 'Felix Adeyemi',
]

BOOKS = [
    ('The Glass Orchard', 'Fiction', 'Elena Marsh', 499, 399, 312, True, False),
    ('Salt and Static', 'Fiction', 'Devon Cole', 449, None, 288, False, False),
    ('The Quiet Between Stations', 'Fiction', 'Naomi Okafor', 399, None, 264, False, True),
    ('Drift Protocol', 'Science Fiction', 'Tobias Lindqvist', 599, 499, 402, True, True),
    ('The Last Ansible', 'Science Fiction', 'Marcus Webb', 549, None, 356, False, False),
    ('Colony Zero', 'Science Fiction', 'Felix Adeyemi', 479, None, 320, False, False),
    ('Crown of Cinder', 'Fantasy', 'Ayesha Farooqi', 649, 549, 448, True, True),
    ('The Wolf Tithe', 'Fantasy', 'Ingrid Solberg', 599, None, 412, False, False),
    ('Songs for the Drowned City', 'Fantasy', 'Julian Cross', 529, None, 376, False, False),
    ('The Cartographer\'s Widow', 'Mystery & Thriller', 'Sana Iqbal', 459, 399, 298, True, False),
    ('Nine Doors on Ashcombe Lane', 'Mystery & Thriller', 'Rohan Kapoor', 429, None, 276, False, True),
    ('The Second Alibi', 'Mystery & Thriller', 'Priya Menon', 399, None, 254, False, False),
    ('Everything We Almost Said', 'Romance', 'Elena Marsh', 349, 299, 224, True, False),
    ('The Marriage Clause', 'Romance', 'Naomi Okafor', 379, None, 240, False, True),
    ('Letters to a Younger Self', 'Non-Fiction', 'Marcus Webb', 349, None, 208, False, False),
    ('The Attention Economy', 'Non-Fiction', 'Tobias Lindqvist', 499, 449, 296, True, False),
    ('An Unfinished Revolution', 'Biography', 'Ayesha Farooqi', 549, None, 368, False, True),
    ('Ordinary Genius', 'Biography', 'Devon Cole', 479, None, 312, False, False),
    ('Atomic Focus', 'Self-Help', 'Ingrid Solberg', 349, 299, 216, True, True),
    ('The Practice of Enough', 'Self-Help', 'Julian Cross', 329, None, 192, False, False),
    ('The Silk Road Ledger', 'History', 'Sana Iqbal', 599, None, 424, False, False),
    ('Empires of Salt', 'History', 'Rohan Kapoor', 549, 479, 388, True, False),
    ('The Paper Lantern Festival', "Children's", 'Priya Menon', 249, None, 48, False, False),
    ('Bramble the Brave', "Children's", 'Felix Adeyemi', 279, None, 56, False, True),
]


class Command(BaseCommand):
    help = 'Seeds the database with sample genres, authors, and 20+ books for demo purposes.'

    def handle(self, *args, **options):
        genre_objs = {}
        for name, desc in GENRES:
            genre, _ = Genre.objects.get_or_create(name=name, defaults={'description': desc})
            genre_objs[name] = genre
        self.stdout.write(self.style.SUCCESS(f'Genres ready: {len(genre_objs)}'))

        author_objs = {}
        for name in AUTHORS:
            author, _ = Author.objects.get_or_create(
                name=name,
                defaults={'bio': f'{name} is a celebrated author known for vivid, character-driven storytelling.'}
            )
            author_objs[name] = author
        self.stdout.write(self.style.SUCCESS(f'Authors ready: {len(author_objs)}'))

        created_count = 0
        for i, (title, genre_name, author_name, price, discount, pages, featured, bestseller) in enumerate(BOOKS):
            isbn = f'978{1000000000 + i * 37}'[:13]
            stock = random.choice([0, 3, 5, 12, 25, 40])
            book, created = Book.objects.get_or_create(
                title=title,
                defaults={
                    'author': author_objs[author_name],
                    'genre': genre_objs[genre_name],
                    'isbn': isbn,
                    'description': (
                        f'"{title}" is a {genre_name.lower()} novel by {author_name} that has '
                        f'captivated readers with its distinctive voice and pacing. A shelf '
                        f'favourite for readers who like to underline their favourite lines.'
                    ),
                    'price': Decimal(price),
                    'discount_price': Decimal(discount) if discount else None,
                    'stock': stock,
                    'pages': pages,
                    'publisher': 'Chapter & Verse Press',
                    'publication_date': date(2018 + (i % 7), (i % 12) + 1, (i % 27) + 1),
                    'is_active': True,
                    'is_featured': featured,
                    'is_bestseller': bestseller,
                }
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Books created: {created_count} (total in catalog: {Book.objects.count()})'))
        self.stdout.write(self.style.SUCCESS('Seeding complete. Run "python manage.py createsuperuser" if you have not already, then visit /admin/ to add cover images.'))
