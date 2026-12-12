from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from PIL import Image, ImageOps


class Command(BaseCommand):
    help = "Créer les aperçus WebP du portfolio sans modifier les originaux."

    def handle(self, *args, **options):
        for source in (Path(settings.MEDIA_ROOT) / 'galleries').glob('*'):
            if source.suffix.lower() not in {'.png', '.jpeg', '.jpg'} or source.name.startswith('.'):
                continue
            target = source.with_name(source.name + '.webp')
            if target.exists() and target.stat().st_mtime_ns >= source.stat().st_mtime_ns:
                continue
            try:
                with Image.open(source) as image:
                    image.thumbnail((1280, 1600))
                    preview = ImageOps.exif_transpose(image)
                    preview.save(target, 'WEBP', quality=84)
                self.stdout.write(f'{source.name} : {source.stat().st_size} → {target.stat().st_size}')
            except OSError as error:
                self.stderr.write(str(error))
