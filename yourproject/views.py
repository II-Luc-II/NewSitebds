from django.contrib import messages
from site_bds.notifications import notify_submission
from django.shortcuts import render, redirect

from yourproject.forms import QuestionForm
from site_bds.services import SERVICES


def your_project(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST, request.FILES, )
        if form.is_valid():
            quote = form.save()
            notify_submission(
                'Nouvelle demande de devis', quote.author, quote.email,
                f'{quote.questions_1} · {quote.questions_2} · {quote.questions_3}\n'
                f'{quote.telephone} · {quote.entreprise or ""}\n{quote.description}',
            )
            messages.success(request, 'Merci, votre demande de devis a bien été envoyée.')
            return redirect('page-success')
        else:
            messages.error(request, 'Merci de vérifier la saisie du formulaire.')

    else:
        service = SERVICES.get(request.GET.get('service'))
        initial = {}
        if service:
            initial = {'questions_1': service['choice'], 'description': service['name'] + ' — '}
        form = QuestionForm(initial=initial)

    context = {
        'form': form,
        'estimates': {item['choice']: item for item in SERVICES.values()},
    }

    return render(request, 'yourproject/your-project.html', context)


def page_success(request):
    return render(request, 'site/confirmation.html', {'title': 'Demande de devis'})
