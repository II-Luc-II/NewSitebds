import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.html import strip_tags

from customer.forms import TicketClientForm
from customer.models import Customer, Documents, Fonctions, MyProject, Ticket
from newsletter.forms import NewsletterSubscriptionForm
from newsletter.models import Newsletter

from .ContactForm import ContactForm, ContactFormPopUp
from .models import ALaUne, Ask, Blogs, Gallery, Team, Testimonials, Videos
from .notifications import notify_submission
from .services import SERVICES

logger = logging.getLogger(__name__)


def is_superuser(user):
    return user.is_superuser


# Référencement et pages d’erreur

def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /account/",
        "Disallow: /site_gadgetes/",
        "Sitemap: https://site.bds38.com/sitemap.xml"
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def handle404(request, exception):
    return render(request, '404.html', status=404)


def handle500(request):
    return render(request, '500.html', status=500)


def handle502(request):
    return render(request, '502.html', status=502)


# Accueil et prestations

def service(request, slug):
    if slug not in SERVICES:
        raise Http404
    return render(request, 'site/service.html', {'service': SERVICES[slug], 'slug': slug})


def index(request):
    gallery = Gallery.objects.filter(is_published=True).order_by("-created_at")
    testimonials = Testimonials.objects.filter(is_published=True)
    team = Team.objects.filter(is_published=True)
    ask = Ask.objects.filter(is_published=True)
    a_la_une = ALaUne.objects.all().first()
    video = Videos.objects.filter(on_line=True).first()

    context = {
        'gallery': gallery,
        'services': SERVICES,
        'testimonials': testimonials,
        'team': team,
        'ask': ask,
        'a_la_une': a_la_une,
        'video': video,
    }
    return render(request, 'site/index.html', context)


# Espace client

@login_required(login_url='account_login')
def account(request):
    """Afficher la rubrique demandée et conserver le formulaire en cas d’erreur."""
    customer = Customer.objects.filter(user=request.user).first()
    if not customer:
        return render(request, 'site/complete_profile.html')

    section = request.GET.get('section', 'overview')
    if section not in ('projects', 'documents', 'tickets', 'new', 'profile'):
        section = 'overview'
    # Toutes les listes sont limitées au profil connecté.
    projects = MyProject.objects.filter(user=customer).order_by('-created_at')
    documents = Documents.objects.filter(user=customer).order_by('-created_at')
    tickets = Ticket.objects.filter(customer=customer).select_related('project').order_by('-updated_at')
    form = None
    if request.method == "POST":
        section = "new"
        form = TicketClientForm(request.POST, request.FILES, customer=customer)
        if form.is_valid():
            ticket = form.save(commit=False)

            ticket.customer = customer
            ticket.status = Ticket.OPEN

            ticket.save()

            messages.success(request, 'Votre ticket est bien enregistré')
            return redirect('customer:tickets_details', ticket.pk)
        messages.error(request, 'Validation impossible, merci de vérifier le formulaire.')
    elif section == 'new':
        form = TicketClientForm(customer=customer, initial={'project': request.GET.get('project')})

    context = {
        'section': section,
        "customer": customer,
        "projects": projects[:3] if section == 'overview' else projects,
        "documents": documents,
        "form": form,
        "tickets": tickets[:3] if section == 'overview' else tickets,
    }
    if section == 'overview':
        context.update(project_count=projects.count(), ticket_count=tickets.count())
    return render(request, "site/account.html", context)


@login_required(login_url='account_login')
def details_my_project(request, project_id):
    # Vérifier le propriétaire avant de charger les documents du compte.
    project = get_object_or_404(
        MyProject.objects.select_related('user'),
        pk=project_id,
        user__user=request.user,
    )
    documents = Documents.objects.filter(user=project.user).order_by('-created_at')
    functions = Fonctions.objects.filter(project=project)

    context = {
        'section': 'projects',
        'customer': project.user,
        'project': project,
        'documents': documents,
        "functions": functions,
    }

    return render(request, 'site/details-my-project.html', context)


# Contact public et fenêtre de contact rapide

def contact(request):
    """Afficher le formulaire complet et ses erreurs de validation."""
    form = ContactForm(request.POST, request.FILES) if request.method == 'POST' else ContactForm()
    if request.method == 'POST':
        if form.is_valid():
            save_contact(form)
            messages.success(request, 'Merci, votre message est enregistré.')
            return redirect('page-success-client')

        logger.warning("Champs de contact invalides : %s", list(form.errors))
        messages.error(request, 'Merci de vérifier les informations du formulaire.')

    return render(request, 'site/contact.html', {'form': form})


def save_contact(form):
    """Enregistrer le message avant de notifier le destinataire."""
    entry = form.save()
    notify_submission('Nouveau message de contact', entry.name, entry.email,
                      f'{entry.subject}\n{strip_tags(entry.message)}')


def contact_form_view(request):
    """En cas d’erreur, reprendre la saisie sur la page Contact."""
    if request.method != "POST":
        return redirect('contact')
    form = ContactFormPopUp(request.POST, request.FILES)
    if form.is_valid():
        save_contact(form)
        messages.success(request, 'Merci, votre message est enregistré.')
        return redirect('index')
    messages.error(request, 'Merci de vérifier les informations du formulaire.')
    return render(request, 'site/contact.html', {'form': form, 'popup': True})


# Newsletter et confirmations

def add_news_letter(request):
    if request.method == "POST":
        form = NewsletterSubscriptionForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            obj, created = Newsletter.objects.get_or_create(email=email)
            if not created:
                messages.error(request, 'Vous êtes déjà inscrit à la newsletter.')
            else:
                messages.success(request, 'Vous êtes bien inscrit à la newsletter.')
            return redirect(reverse('index') + '#newsletter')
        else:
            messages.error(request, "Merci de valider le formulaire.")
            return redirect(reverse('index') + '#newsletter')


def page_success_client(request):
    return render(request, 'site/confirmation.html', {'title': 'Message'})


def privacy(request):
    return render(request, 'site/privacy.html')


def contact_message_newsletter(request):
    news_letter = Newsletter.objects.all().order_by('-created_at').first()
    html = f"""
           <p>Bonjour Luc.</p>
           <p>Un nouveau client vient de s'abonner à la news-letter : <br>
           {news_letter.email}<br>
           sur le site 'BDS' le {news_letter.created_at}</p>
           """

    # Créer un objet EmailMessage
    msg = EmailMessage(
        "Client news-letter",
        html,
        "contact@bds38.com",
        ["contact@bds38.com"],
    )

    # Définir le type de contenu de l'email comme HTML
    msg.content_subtype = 'html'
    # Envoyer l'email
    msg.send()

    url = reverse('index') + '#newsletter'
    return redirect(url)


# Actualités et réalisations publiées

def news(request):
    blogs = Blogs.objects.filter(en_ligne=True).order_by('-created_at')

    context = {
        'blogs': blogs,
    }
    return render(request, 'site/news.html', context)


def blog_single(request, blog_id):
    blog = get_object_or_404(Blogs, id=blog_id, en_ligne=True)
    return render(request, 'site/blog-single.html', {'blog': blog})


def gallery_single(request, gallery_id):
    gallery = get_object_or_404(Gallery, pk=gallery_id, is_published=True)
    gallery_all = Gallery.objects.filter(is_published=True).exclude(pk=gallery_id)[:3]

    context = {
        'gallery': gallery,
        'gallery_all': gallery_all,
    }

    return render(request, 'site/gallery-single.html', context)

