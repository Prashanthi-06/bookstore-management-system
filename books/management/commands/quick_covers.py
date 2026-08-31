
import os
from django.core.management.base import BaseCommand
from books.models import Book


class Command(BaseCommand):
    help = "Attach cover images to books using exact slug filenames"

    def handle(self, *args, **kwargs):
        covers_folder = os.path.join(os.getcwd(), "covers")

        if not os.path.exists(covers_folder):
            self.stdout.write(
                self.style.ERROR("covers folder not found!")
            )
            return

        attached = 0

        for filename in os.listdir(covers_folder):
            name, ext = os.path.splitext(filename)

            if ext.lower() not in [".jpg", ".jpeg", ".png", ".webp"]:
                continue

            try:
                book = Book.objects.get(slug=name)

                image_path = os.path.join(covers_folder, filename)

                with open(image_path, "rb") as image_file:
                    book.image.save(
                        filename,
                        image_file,
                        save=True
                    )

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Attached {filename} -> {book.title}"
                    )
                )

                attached += 1

            except Book.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(
                        f"No book found for: {filename}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. Attached {attached} image(s)."
            )
        )

