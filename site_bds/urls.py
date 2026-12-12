from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from . import views
from .sitemaps import StaticViewSitemap

sitemaps = {'static': StaticViewSitemap}

urlpatterns = [
    # Accueil et contenus publics
    path('', views.index, name='index'),
    path('prestations/<slug:slug>/', views.service, name='service'),
    path('privacy', views.privacy, name='privacy'),
    path('news', views.news, name='news'),
    path('blog-single/<int:blog_id>', views.blog_single, name='blog_single'),
    path('gallery-single/<int:gallery_id>', views.gallery_single, name='gallery_single'),

    # Contact, newsletter et confirmation
    path('contact', views.contact, name='contact'),
    path('contact-form/', views.contact_form_view, name='contact_form_view'),
    path('add-news-letter', views.add_news_letter, name='add-news-letter'),
    path('add-news-letter-message', views.contact_message_newsletter, name='contact_message_newsletter'),
    path('page-success-client', views.page_success_client, name='page-success-client'),

    # Espace client et authentification
    path('account', views.account, name='account'),
    path('details-my-project/<int:project_id>/', views.details_my_project, name='details_my_project'),
    path('accounts/', include('allauth.urls')),

    # Référencement
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),
    path('robots.txt', views.robots_txt),
]

handler404 = views.handle404
handler500 = views.handle500
handler502 = views.handle502
