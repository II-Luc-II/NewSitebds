from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Blogs, Gallery
from .services import SERVICES


class StaticViewSitemap(Sitemap):
    def items(self):
        return [
            *(reverse(page) for page in ('index', 'contact', 'your-project', 'news')),
            *(reverse('service', args=[slug]) for slug in SERVICES),
            *(reverse('blog_single', args=[pk]) for pk in
              Blogs.objects.filter(en_ligne=True).values_list('pk', flat=True)),
            *(reverse('gallery_single', args=[pk]) for pk in
              Gallery.objects.filter(is_published=True).values_list('pk', flat=True)),
        ]

    def location(self, item):
        return item
