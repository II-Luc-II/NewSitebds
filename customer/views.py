import os

from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import EmailMessage
from django.core.paginator import Paginator
from django.db.models import Q, ProtectedError
from django.http import Http404, HttpResponse, HttpResponseForbidden
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.timezone import now
from django.views.decorators.http import require_POST

from customer.forms import AdminTicketForm, CustomerForm, CustomerAdminForm, ProjectForm, DocumentsForm, TicketMessageForm
from customer.models import Customer, MyProject, Documents, Fonctions, Ticket
from newsletter.models import NewsletterSubscriber
from newsletter.views import request_newsletter_subscription
from site_bds.models import Contact
from site_bds.views import is_superuser
from yourproject.models import Question


@login_required
def add_profil_customer(request):
    user = request.user

    # -------------------------------------------------
    # Vérifier si le profil existe déjà
    # -------------------------------------------------
    if Customer.objects.filter(user=user).exists():
        messages.warning(
            request,
            "Vous avez déjà un profil.",
        )
        return redirect("account")

    # -------------------------------------------------
    # État actuel de la newsletter
    # -------------------------------------------------
    newsletter_subscriber = (
        NewsletterSubscriber.objects
        .filter(email__iexact=user.email)
        .first()
    )

    newsletter_is_active = (
        newsletter_subscriber is not None
        and newsletter_subscriber.is_active
        and newsletter_subscriber.is_confirmed
    )

    # -------------------------------------------------
    # POST
    # -------------------------------------------------
    if request.method == "POST":
        form = CustomerForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():

            # -------------------------------------------------
            # Création du profil Customer
            # -------------------------------------------------
            customer = form.save(commit=False)

            customer.user = user
            customer.email = user.email
            customer.register_web = True

            customer.save()

            # -------------------------------------------------
            # Mise à jour du User Django
            # -------------------------------------------------
            user.first_name = form.cleaned_data["first_name"]
            user.last_name = form.cleaned_data["last_name"]

            user.save(
                update_fields=[
                    "first_name",
                    "last_name",
                ]
            )

            # -------------------------------------------------
            # Newsletter
            # -------------------------------------------------
            wants_newsletter = form.cleaned_data.get(
                "newsletter",
                False,
            )

            # -------------------------------------------------
            # L'utilisateur souhaite s'inscrire
            # -------------------------------------------------
            if wants_newsletter:

                # Déjà inscrit et confirmé :
                # aucune action nécessaire.
                if not (
                    newsletter_subscriber
                    and newsletter_subscriber.is_active
                    and newsletter_subscriber.is_confirmed
                ):
                    (
                        newsletter_subscriber,
                        created,
                        confirmation_sent,
                    ) = request_newsletter_subscription(
                        request,
                        user.email,
                    )

                    if confirmation_sent:
                        messages.info(
                            request,
                            "Un e-mail de confirmation vous a été "
                            "envoyé pour valider votre inscription "
                            "à la newsletter.",
                        )

            # -------------------------------------------------
            # L'utilisateur ne souhaite pas être inscrit
            # -------------------------------------------------
            else:
                if (
                    newsletter_subscriber
                    and newsletter_subscriber.is_active
                ):
                    newsletter_subscriber.unsubscribe()

                    messages.info(
                        request,
                        "Vous avez été désinscrit de la newsletter.",
                    )

            # -------------------------------------------------
            # Succès
            # -------------------------------------------------
            messages.success(
                request,
                "Votre profil a été créé avec succès.",
            )

            return redirect("account")

        # -------------------------------------------------
        # Formulaire invalide
        # -------------------------------------------------
        messages.error(
            request,
            "Erreur dans le formulaire. "
            "Vérifiez vos informations.",
        )

    # -------------------------------------------------
    # GET
    # -------------------------------------------------
    else:
        form = CustomerForm(
            initial={
                "newsletter": newsletter_is_active,
            }
        )

    # -------------------------------------------------
    # Template
    # -------------------------------------------------
    context = {
        "form": form,
        "newsletter_subscriber": newsletter_subscriber,
    }

    return render(
        request,
        "add-profil-customer.html",
        context,
    )


@login_required
def edit_profil_customer(request, user_id):
    user = request.user

    # -------------------------------------------------
    # Récupération du profil de l'utilisateur connecté
    # -------------------------------------------------
    customer = get_object_or_404(
        Customer,
        user=user,
    )

    # -------------------------------------------------
    # Newsletter
    # -------------------------------------------------
    newsletter_subscriber = (
        NewsletterSubscriber.objects
        .filter(email__iexact=user.email)
        .first()
    )

    newsletter_is_active = (
        newsletter_subscriber is not None
        and newsletter_subscriber.is_active
        and newsletter_subscriber.is_confirmed
    )

    # -------------------------------------------------
    # Ancienne image
    # -------------------------------------------------
    old_image = (
        customer.image.path
        if customer.image and customer.image.name
        else None
    )

    # -------------------------------------------------
    # POST
    # -------------------------------------------------
    if request.method == "POST":
        form = CustomerForm(
            request.POST,
            request.FILES,
            instance=customer,
        )

        if form.is_valid():

            # -------------------------------------------------
            # Suppression de l'ancienne image
            # si une nouvelle est envoyée
            # -------------------------------------------------
            if "image" in request.FILES:
                if old_image and os.path.exists(old_image):
                    os.remove(old_image)

            # -------------------------------------------------
            # Enregistrement du profil Customer
            # -------------------------------------------------
            customer = form.save(commit=False)

            # L'e-mail vient du compte utilisateur
            # et ne peut pas être modifié depuis le profil.
            customer.email = user.email

            customer.save()

            # -------------------------------------------------
            # Mise à jour du User Django
            # -------------------------------------------------
            user.first_name = form.cleaned_data["first_name"]
            user.last_name = form.cleaned_data["last_name"]

            user.save(
                update_fields=[
                    "first_name",
                    "last_name",
                ]
            )

            # -------------------------------------------------
            # Newsletter
            # -------------------------------------------------
            wants_newsletter = form.cleaned_data.get(
                "newsletter",
                False,
            )

            # -------------------------------------------------
            # Inscription à la newsletter
            # -------------------------------------------------
            if wants_newsletter:

                # Si l'inscription n'est pas déjà
                # active ET confirmée
                if not (
                    newsletter_subscriber
                    and newsletter_subscriber.is_active
                    and newsletter_subscriber.is_confirmed
                ):
                    (
                        newsletter_subscriber,
                        created,
                        confirmation_sent,
                    ) = request_newsletter_subscription(
                        request,
                        user.email,
                    )

                    if confirmation_sent:
                        messages.info(
                            request,
                            "Un e-mail de confirmation vous a été "
                            "envoyé pour valider votre inscription "
                            "à la newsletter.",
                        )

            # -------------------------------------------------
            # Désinscription de la newsletter
            # -------------------------------------------------
            else:
                if (
                    newsletter_subscriber
                    and newsletter_subscriber.is_active
                ):
                    newsletter_subscriber.unsubscribe()

                    messages.info(
                        request,
                        "Vous avez été désinscrit de la newsletter.",
                    )

            # -------------------------------------------------
            # Succès
            # -------------------------------------------------
            messages.success(
                request,
                "Votre profil a été modifié avec succès.",
            )

            return redirect("account")

        # -------------------------------------------------
        # Formulaire invalide
        # -------------------------------------------------
        messages.error(
            request,
            "Erreur lors de la modification du profil. "
            "Vérifiez vos informations.",
        )

    # -------------------------------------------------
    # GET
    # -------------------------------------------------
    else:
        form = CustomerForm(
            instance=customer,
            initial={
                "newsletter": newsletter_is_active,
            },
        )

    # -------------------------------------------------
    # Template
    # -------------------------------------------------
    context = {
        "form": form,
        "customer": customer,
        "newsletter_subscriber": newsletter_subscriber,
    }

    return render(
        request,
        "edit-profil-customer.html",
        context,
    )


# ----------------- administration for dmin ----------------------

def admin_section(request, key, context):
    template = f'admin-customer/partials/{ADMIN_SECTIONS[key][3]}.html'
    if request.headers.get('HX-Request') == 'true' and not request.headers.get('HX-History-Restore-Request'):
        return render(request, template, context)
    counts = {
        'messages': Contact.objects.filter(checked=False).count(),
        'devis': Question.objects.filter(checked=False).count(),
        'tickets': Ticket.objects.filter(status__in=[Ticket.OPEN, Ticket.IN_PROGRESS]).count(),
    }
    context.update({
        'current_section': key,
        'section_template': template,
        'navigation': [
            (slug, title, icon, counts.get(slug))
            for slug, (title, icon, _, _) in ADMIN_SECTIONS.items()
        ],
    })
    return render(request, 'admin-customer/administration.html', context)


@user_passes_test(is_superuser)
def administration(request):
    key = request.GET.get('section', 'dashboard')
    if key not in ADMIN_SECTIONS:
        key = 'dashboard'
    # Les écritures restent sur les routes dédiées de chaque formulaire.
    if request.method != 'GET':
        return redirect('customer:administration')
    return ADMIN_SECTIONS[key][2](request)


@user_passes_test(is_superuser)
def dashboard_partial(request):
    projects = MyProject.objects.select_related('user').order_by('-created_at')
    return admin_section(request, 'dashboard', {
        'customers_count': Customer.objects.count(),
        'projects': projects[:5],
        'projects_count': projects.count(),
        'documents_count': Documents.objects.count(),
        'open_count': Ticket.objects.filter(status__in=[Ticket.OPEN, Ticket.IN_PROGRESS]).count(),
    })


@user_passes_test(is_superuser)
def members_partial(request):

    if request.method == "POST":
        form = CustomerAdminForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Le client est bien enregistré")
            return redirect(reverse('customer:administration') + '?section=members')
        else:
            messages.error(request, "Vérifiez les champs du formulaire client.")
    else:
        form = CustomerAdminForm()

    context = member_page(request)
    context['form'] = form
    return admin_section(request, 'members', context)


def member_page(request):
    q = request.GET.get("q", "").strip()
    page_number = request.GET.get("page", 1)

    qs = Customer.objects.filter().order_by("-last_name")

    if q:
        qs = qs.filter(
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(mail__icontains=q) |
            Q(phone__icontains=q) |
            Q(entreprise__icontains=q)
        )

    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(page_number)

    return {
        "page_obj": page_obj,
        "q": q,
    }


@user_passes_test(is_superuser)
def members_table(request):
    context = member_page(request)
    return render(request, "admin-customer/partials/_members_table_block.html", context)


@user_passes_test(is_superuser)
def edit_members_partial(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == "POST":
        form = CustomerAdminForm(request.POST, request.FILES, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Le membre a bien été modifié.")

            resp = HttpResponse("")
            resp["HX-Trigger"] = "memberUpdated"
            return resp
    else:
        form = CustomerAdminForm(instance=customer)

    context = {
        "customer": customer,
        "form": form,
    }

    return render(request, "admin-customer/partials/_edit_member_modal.html", context)


@user_passes_test(is_superuser)
def delete_member(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == "POST":
        try:
            customer.delete()
            messages.success(request, "L’adhérent a bien été supprimé.")
        except ProtectedError:
            messages.error(
                request,
                "Impossible de supprimer le client : il est lié à des applications."
            )

        return redirect(reverse('customer:administration') + '?section=members')

    return redirect(reverse('customer:administration') + '?section=members')


@user_passes_test(is_superuser)
def modal_close(request):
    return HttpResponse("")


@user_passes_test(is_superuser)
def details_client_admin(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)
    projects = MyProject.objects.filter(user=customer)
    context = {
        "customer": customer,
        "projects": projects,
    }

    return render(request, "admin-customer/details-client-admin.html", context)


# ----------------- Projects for dmin ----------------------

@user_passes_test(is_superuser)
def project_partial(request):
    if request.method == "POST":
        project_form = ProjectForm(request.POST)

        if project_form.is_valid():
            project_form.save()
            messages.success(request, "Projet enregistré.")
            return redirect(reverse('customer:administration') + '?section=project')
        else:
            messages.error(request, "Erreur dans le formulaire.")
    else:
        project_form = ProjectForm()

    projects = MyProject.objects.select_related('user').order_by('-created_at')

    context = {
        "project_form": project_form,
        "projects": projects,
    }

    return admin_section(request, 'project', context)


@user_passes_test(is_superuser)
def edit_project(request, project_id):
    project = get_object_or_404(MyProject, id=project_id)

    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Le projet a bien été modifié.")
            return redirect(reverse('customer:administration') + '?section=project')
        else:
            messages.error(request, "Le formulaire contient des erreurs.")
    else:
        form = ProjectForm(instance=project)

    context = {
        "form": form,
        "project": project,
    }
    return render(request, "admin-customer/edit_project.html", context)


@user_passes_test(is_superuser)
def details_project(request, project_id):
    project = get_object_or_404(MyProject, pk=project_id)

    documents = Documents.objects.filter(user=project.user).select_related("user").order_by("-created_at")
    functions = Fonctions.objects.filter(project=project)

    context = {
        'project': project,
        'documents': documents,
        "functions": functions,
    }

    return render(request, "admin-customer/details-project.html", context)


@user_passes_test(is_superuser)
@require_POST
def delete_project(request, project_id):
    project = get_object_or_404(MyProject, id=project_id)

    try:
        project.delete()
        messages.success(request, "Le projet a bien été supprimé.")
        return redirect(reverse('customer:administration') + '?section=project')

    except ProtectedError:
        messages.error(
            request,
            "Impossible de supprimer ce projet : il contient encore des fonctions liées."
        )
        return redirect("customer:details_project", project_id)


# ----------------- Ajout doc clients----------------------

@user_passes_test(is_superuser)
def add_documents_clients_partial(request):
    if request.method == "POST":
        form = DocumentsForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Le document est enregistré.')
            return redirect(reverse('customer:administration') + '?section=documents')
        else:
            messages.error(request, "Le formulaire contient des erreurs.")
    else:
        form = DocumentsForm()

    return admin_section(request, 'documents', {
        'form': form,
        'documents': Documents.objects.select_related('user').order_by('-created_at'),
    })


@user_passes_test(is_superuser)
def edit_documents_clients_partial(request, document_id):
    document = get_object_or_404(Documents, id=document_id)

    if request.method == "POST":
        form = DocumentsForm(request.POST, request.FILES, instance=document)
        old_document = document.document.path if document.document else None

        if form.is_valid():

            # Nouveau fichier uploadé
            if 'document' in request.FILES:
                if old_document and os.path.exists(old_document):
                    os.remove(old_document)

            form.save()
            messages.success(request, 'Le document est enregistré.')
            return redirect(reverse('customer:administration') + '?section=documents')
        else:
            messages.error(request, "Le formulaire contient des erreurs.")
    else:
        form = DocumentsForm(instance=document)

    context = {
        "form": form,
        "document": document,
    }
    return render(request, 'admin-customer/partials/_edit-client-doc.html'
                  if request.headers.get('HX-Request') else 'admin-customer/edit_document.html', context)


@user_passes_test(is_superuser)
@require_POST
def delete_document(request, document_id):
    document = get_object_or_404(Documents, id=document_id)
    project_id = request.POST.get('project', '')
    project = MyProject.objects.filter(pk=project_id, user=document.user).first() if project_id.isdecimal() else None

    document.delete()

    messages.success(request, "Le document a bien été supprimé.")

    if project:
        return redirect("customer:details_project", project.id)
    return redirect(reverse('customer:administration') + '?section=documents')


# ----------------- Messages clients----------------------

@user_passes_test(is_superuser)
def messages_clients_partial(request):
    messages_clients = Contact.objects.filter(checked=False)
    messages_clients_checked = Contact.objects.all().order_by('-created_at')

    context = {
        "messages_clients": messages_clients,
        "messages_clients_checked": messages_clients_checked,
    }
    return admin_section(request, 'messages', context)


@user_passes_test(is_superuser)
def message_clients_details_partial(request, message_client_id):
    message_client = get_object_or_404(Contact, id=message_client_id)

    context = {
        "message_client": message_client,
    }
    return render(request, 'admin-customer/partials/_message-client-details.html', context)


@user_passes_test(is_superuser)
@require_POST
def delete_message(request, message_client_id):
    message_client = get_object_or_404(Contact, id=message_client_id)

    message_client.delete()

    messages.success(request, "Le message a bien été supprimé.")

    return redirect(reverse("customer:administration") + "?section=messages")


@user_passes_test(is_superuser)
@require_POST
def checked_message(request, message_client_id):
    message_client = get_object_or_404(Contact, id=message_client_id)

    message_client.checked = request.POST.get("checked") == "on"
    message_client.save()

    messages.success(request, "Le statut du message a bien été mis à jour.")

    return redirect(reverse("customer:administration") + "?section=messages")


# ----------------- Devis clients----------------------

@user_passes_test(is_superuser)
def devis_clients_partial(request):
    devis = Question.objects.all().order_by('-created_at')

    context = {
        "devis": devis,
    }
    return admin_section(request, 'devis', context)


@user_passes_test(is_superuser)
def devis_details_partial(request, devi_id):
    devi = get_object_or_404(Question, id=devi_id)

    context = {
        "devi": devi,
    }
    return render(request, 'admin-customer/partials/_devis-details.html', context)


@user_passes_test(is_superuser)
@require_POST
def delete_devis(request, devi_id):
    devi = get_object_or_404(Question, id=devi_id)

    devi.delete()

    messages.success(request, "Le devi a bien été supprimé.")

    return redirect(reverse('customer:administration') + '?section=devis')


@user_passes_test(is_superuser)
@require_POST
def checked_devis(request, devi_id):
    devi = get_object_or_404(Question, id=devi_id)

    devi.checked = request.POST.get("checked") == "on"
    devi.save()

    messages.success(request, "Le statut du devis a bien été mis à jour.")

    return redirect(reverse("customer:administration") + "?section=devis")


# ----------------- Projects for dmin ----------------------

@user_passes_test(is_superuser)
def tickets_partial(request):
    form = AdminTicketForm(request.POST, request.FILES) if request.method == 'POST' else AdminTicketForm()
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Ticket créé.')
        return redirect(reverse('customer:administration') + '?section=tickets')
    return admin_section(request, 'tickets', {
        'tickets': Ticket.objects.select_related('customer', 'project').order_by('-created_at'),
        'ticket_form': form,
    })


@login_required
def tickets_details(request, ticket_id):
    tickets = Ticket.objects.all() if request.user.is_superuser else Ticket.objects.filter(customer__user=request.user)
    ticket = get_object_or_404(tickets, id=ticket_id)
    messages_ticket = ticket.messages.all()
    message_form = TicketMessageForm()

    context = {
        "ticket": ticket,
        "messages_ticket": messages_ticket,
        "message_form": message_form,
    }

    return render(request, "admin-customer/details-ticket.html", context)


@login_required
@require_POST
def add_ticket_message(request, ticket_id):
    tickets = Ticket.objects.all() if request.user.is_superuser else Ticket.objects.filter(customer__user=request.user)
    ticket = get_object_or_404(tickets, id=ticket_id)

    if request.method == "POST":
        form = TicketMessageForm(request.POST, request.FILES)

        if form.is_valid():
            msg = form.save(commit=False)
            msg.ticket = ticket
            msg.author = request.user
            msg.save()

            # Statut automatique
            if request.user.is_superuser:
                ticket.status = Ticket.WAITING_CLIENT
            else:
                ticket.status = Ticket.IN_PROGRESS

            ticket.save()

            # Notification mail simple
            if request.user.is_superuser:
                recipient = ticket.customer.mail
            else:
                recipient = "contact@bds38.com"

            if recipient:
                EmailMessage(
                    subject=f"Nouvelle réponse ticket : {ticket.title}",
                    body=f"Une nouvelle réponse a été ajoutée au ticket : {ticket.title}",
                    from_email="BDS <contact@bds38.com>",
                    to=[recipient],
                ).send(fail_silently=True)

            if not request.headers.get('HX-Request'):
                return redirect('customer:tickets_details', ticket.id)
            messages_ticket = ticket.messages.all()

            html = render_to_string(
                "admin-customer/partials/_ticket-conversation.html",
                {
                    "ticket": ticket,
                    "messages_ticket": messages_ticket,
                    "message_form": TicketMessageForm(),
                },
                request=request
            )

            return HttpResponse(html)

    messages_ticket = ticket.messages.all()
    if not request.headers.get('HX-Request'):
        return render(request, 'admin-customer/details-ticket.html', {
            'ticket': ticket, 'messages_ticket': messages_ticket, 'message_form': form,
        })

    html = render_to_string(
        "admin-customer/partials/_ticket-conversation.html",
        {
            "ticket": ticket,
            "messages_ticket": messages_ticket,
            "message_form": form,
        },
        request=request
    )

    return HttpResponse(html)


@login_required
@require_POST
def close_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    # sécurité client
    if not request.user.is_superuser:
        customer = get_object_or_404(Customer, user=request.user)
        if ticket.customer != customer:
            return HttpResponseForbidden()

    ticket.status = Ticket.CLOSED
    ticket.closed_at = timezone.now()
    ticket.save()

    messages.success(request, "Le ticket a bien été clôturé.")

    return redirect("customer:tickets_details", ticket.id)


@login_required
@require_POST
def delete_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    # sécurité client
    if not request.user.is_superuser:
        customer = get_object_or_404(Customer, user=request.user)

        if ticket.customer != customer:
            return HttpResponseForbidden()

    ticket.delete()

    messages.success(request, "Le ticket a bien été supprimé.")

    if request.user.is_superuser:
        return redirect(reverse('customer:administration') + '?section=tickets')

    return redirect("account")


ADMIN_SECTIONS = {
    'dashboard': ('Synthèse', 'grid', dashboard_partial, '_dashboard'),
    'members': ('Clients', 'people', members_partial, '_members'),
    'project': ('Projets', 'folder2', project_partial, '_project'),
    'documents': ('Documents', 'file-earmark-arrow-up', add_documents_clients_partial, '_add-client-doc'),
    'messages': ('Messages', 'envelope', messages_clients_partial, '_messages'),
    'devis': ('Devis', 'receipt', devis_clients_partial, '_devis'),
    'tickets': ('Tickets', 'headset', tickets_partial, '_ticket'),
}
