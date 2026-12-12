from .ContactForm import ContactFormPopUp
from .models import Blogs, InfoLegacy, PolicyLegacy, PopUp


# Seules les pages de présentation proposent le contact flottant.
# Les formulaires autonomes (contact, devis, connexion) gardent leur propre éditeur.
QUICK_CONTACT_PAGES = {
    'index', 'service', 'news', 'blog_single', 'gallery_single', 'privacy',
}


def unread_bds(request):
    """Contenus partagés par les gabarits du site."""
    return {
        'popups': PopUp.objects.filter(on_line=True).order_by('?'),
        'info_legacy': InfoLegacy.objects.first(),
        'policy': PolicyLegacy.objects.first(),
        'blogs': Blogs.objects.order_by('-created_at'),
    }


def unread_pop_over(request):
    """Utiliser des identifiants distincts des autres formulaires de la page."""
    match = request.resolver_match
    return {
        'show_quick_contact': bool(match and match.view_name in QUICK_CONTACT_PAGES),
        'popup_form': ContactFormPopUp(auto_id='popup_%s'),
    }
