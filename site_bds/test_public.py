from django.test import TestCase
from django.urls import reverse

from .models import Ask, Blogs, Gallery, Testimonials
from .services import SERVICES


class PublicPagesTest(TestCase):
    def test_public_pages(self):
        for name in ('index', 'your-project', 'contact', 'news', 'privacy'):
            with self.subTest(name=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, '<h1>', count=1)
                self.assertContains(response, '<title>', count=1)

    def test_quick_contact_on_public_pages(self):
        for url in (reverse('index'), reverse('news'), reverse('privacy'),
                    reverse('service', args=[next(iter(SERVICES))])):
            with self.subTest(url=url):
                page = self.client.get(url)
                self.assertContains(page, 'id="contactModal"', count=1)
                self.assertContains(page, 'id="popup_message"', count=1)
                self.assertContains(page, 'django_ckeditor_5/dist/bundle.js', count=1)
                self.assertContains(page, 'bds/quick-contact.js')
                self.assertContains(page, 'for="popup_captcha_1"')
        for name in ('contact', 'your-project', 'account_login'):
            self.assertNotContains(self.client.get(reverse(name)), 'class="quick-launch"')

    def test_quick_contact_submission(self):
        from unittest.mock import patch

        url = reverse('contact_form_view')
        data = {
            'name': 'Alice', 'email': 'alice@example.org', 'subject': 'Projet',
            'message': 'Bonjour, je souhaite créer une boutique en ligne.',
        }
        invalid = self.client.post(url, data)
        self.assertContains(invalid, 'alice@example.org')
        self.assertNotContains(invalid, 'class="quick-launch"')
        with patch('captcha.fields.CaptchaField.clean', return_value='ok'):
            self.assertRedirects(self.client.post(url, data), reverse('index'))

    def test_services(self):
        for slug, service in SERVICES.items():
            response = self.client.get(reverse('service', args=[slug]))
            self.assertContains(response, service['name'])
            quote = self.client.get(reverse('your-project'), {'service': slug})
            self.assertEqual(quote.context['form']['questions_1'].value(), service['choice'])
        self.assertEqual(self.client.get('/prestations/inconnu/').status_code, 404)

    def test_gallery_visibility(self):
        example = Gallery.objects.create(name='Boutique témoin', image='test.png')
        url = reverse('gallery_single', args=[example.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertNotContains(self.client.get('/'), example.name)
        self.assertNotContains(self.client.get('/sitemap.xml'), url)
        example.is_published = True
        example.save()
        for path in ('/', url, '/sitemap.xml'):
            self.assertContains(self.client.get(path), url)

    def test_invalid_quote_keeps_data(self):
        response = self.client.post(reverse('your-project'), {'description': 'Mon projet'})
        self.assertContains(response, 'Mon projet')
        self.assertIn('questions_1', response.context['form'].errors)

    def test_blog_visibility(self):
        article = Blogs.objects.create(title='Conseils pour votre site')
        url = reverse('blog_single', args=[article.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        article.en_ligne = True
        article.save()
        self.assertContains(self.client.get(url), article.title)
        self.assertContains(self.client.get('/sitemap.xml'), url)

    def test_quote_receipt_uses_current_request(self):
        from unittest.mock import patch
        from django.core import mail

        data = dict(questions_1='Application web', questions_2='- 2 000 €',
                    questions_3='Dès que possible', author='Test', telephone='0123456789')
        with patch('captcha.fields.CaptchaField.clean', return_value='ok'):
            for i in range(2):
                response = self.client.post(reverse('your-project'), {
                    **data, 'email': f'test{i}@example.org', 'description': f'Projet {i}',
                })
                self.assertRedirects(response, reverse('page-success'))
        self.assertEqual(len(mail.outbox), 4)
        self.assertIn('Projet 1', mail.outbox[2].body)
        self.assertEqual(mail.outbox[3].to, ['test1@example.org'])

    def test_contact_receipt(self):
        from unittest.mock import patch
        from django.core import mail

        with patch('captcha.fields.CaptchaField.clean', return_value='ok'):
            response = self.client.post(reverse('contact'), {
                'name': 'Client', 'email': 'client@example.org', 'subject': 'Projet',
                'message': 'Bonjour, je souhaite obtenir des renseignements pour la création de mon site internet.',
            })
        self.assertRedirects(response, reverse('page-success-client'))
        self.assertEqual(mail.outbox[1].to, ['client@example.org'])

    def test_project_card_keeps_editor_formatting(self):
        from django.template.loader import render_to_string

        project = Gallery(pk=1, name='Exemple', description=(
            '<p>Site&nbsp;<strong class="x">vitrine</strong> &amp; '
            '<a href="/demo">boutique</a></p><script>hidden()</script>'
        ))
        def card():
            return render_to_string('site/projects.html', {'projects': [project]})

        html = card()
        self.assertIn('Site\xa0<strong>vitrine</strong> &amp; boutique', html)
        self.assertEqual(html.count('<a '), 1)
        self.assertNotIn('hidden()', html)
        project.outcome = '<p><em>' + 'mot ' * 25 + '</em></p>'
        html = card()
        self.assertEqual(html.count('mot'), 22)
        self.assertIn('</em></p>', html)

    def test_testimonial_keeps_full_formatted_review(self):
        review = '<p><strong>Merci</strong> &amp; ' + 'mot ' * 25 + '<em>bravo</em></p>'
        Testimonials.objects.create(name='Camille', job='Cliente', is_published=True,
                                    description=review + '<script>badReview()</script>')
        response = self.client.get('/')
        self.assertContains(response, f'<blockquote>{review}</blockquote>')
        self.assertNotContains(response, 'badReview()')

    def test_faq_keeps_inline_questions_and_formatted_answers(self):
        Ask.objects.create(
            ask='<p>Quel <strong>délai</strong>&nbsp;?</p>',
            response='<p>Selon le projet.</p><ul><li>Étude</li></ul><script>badFAQ()</script>',
            is_published=True,
        )
        response = self.client.get('/')
        self.assertContains(response, '<summary>Quel <strong>délai</strong>\xa0?</summary>')
        self.assertContains(response, '<p>Selon le projet.</p><ul><li>Étude</li></ul>')
        self.assertNotContains(response, 'badFAQ()')

    def test_home_showcase_uses_latest_published_projects(self):
        for number in range(5):
            Gallery.objects.create(name=f'Projet {number}', image='test.png', is_published=True)
        Gallery.objects.create(name='Brouillon', image='draft.png')
        response = self.client.get('/')
        self.assertContains(response, 'class="showcase-slide"', count=4)
        self.assertContains(response, 'class="card" href="/gallery-single/', count=5)
        self.assertNotContains(response, 'Brouillon')
        self.assertContains(response, 'fetchpriority="high"', count=1)
        self.assertContains(response, 'bds/home.js')

    def test_home_with_empty_portfolio(self):
        response = self.client.get('/')
        self.assertContains(response, 'bds/code.svg')
        self.assertNotContains(response, 'class="showcase-slide"')
        self.assertContains(response, 'id="suivi"')
