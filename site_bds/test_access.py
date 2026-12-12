from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from allauth.account.models import EmailAddress

from customer.models import Customer


class ClientAccessTest(TestCase):
    def test_client_journey(self):
        account = reverse('account')
        login = reverse('account_login')
        response = self.client.get(account, follow=True)
        self.assertRedirects(response, f'{login}?next={account}')
        self.assertContains(response, 'name="login"')
        self.assertNotIn(reverse('account_logout'), response.content.decode().split('</header>')[0])
        self.assertNotContains(response, 'id="preloader"')
        user = get_user_model().objects.create_user(
            username='client', email='client@example.org', password='test-account-932')
        EmailAddress.objects.create(user=user, email=user.email, primary=True, verified=True)
        response = self.client.post(login, {
            'login': user.email, 'password': 'test-account-932', 'next': account,
        }, follow=True)
        self.assertRedirects(response, account)
        self.assertContains(response, 'Compléter mon profil')
        Customer.objects.create(user=user, first_name='Camille', last_name='Test', mail=user.email)
        response = self.client.get(account)
        self.assertContains(response, 'Bonjour Camille')
        self.assertNotContains(response, 'id="preloader"')
        self.assertContains(response, 'bds-foot')
        self.assertContains(response, 'bds-head')
        header = response.content.decode().split('</header>')[0]
        for name in ('account', 'account_email', 'account_change_password', 'account_logout'):
            self.assertIn(f'href="{reverse(name)}"', header)
        self.assertIn(reverse('customer:edit_profil_customer', args=[user.pk]), header)
        self.assertNotIn(reverse('admin:index'), header)

    def test_session_pages(self):
        login = self.client.get(reverse('account_login'))
        self.assertContains(login, 'bds/session.css')
        self.assertContains(login, '<h1 ', count=1)
        self.assertContains(login, reverse('account_reset_password'))
        user = get_user_model().objects.create_user(username='session', email='session@example.org')
        self.client.force_login(user)
        logout = self.client.get(reverse('account_logout'))
        self.assertContains(logout, 'bds/session.css')
        self.assertContains(logout, 'Rester connecté')
        self.assertContains(logout, '<h1 ', count=1)
        self.assertIn('_auth_user_id', self.client.session)
        self.client.post(reverse('account_logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_pages_and_darts_link(self):
        user = get_user_model().objects.create_superuser(
            username='gestion', email='gestion@example.org', password='test-account-932')
        self.client.force_login(user)
        create = self.client.get(reverse('customer:add_profil_customer'))
        self.assertContains(create, 'Créer mon profil')
        self.assertContains(create, 'bds/profile.css')
        self.assertIn(reverse('flechettes:index'), create.content.decode().split('</header>')[0])
        Customer.objects.create(user=user, first_name='Camille', last_name='Test', mail=user.email)
        edit_url = reverse('customer:edit_profil_customer', args=[user.pk])
        edit = self.client.get(edit_url)
        self.assertContains(edit, 'Enregistrer les modifications')
        self.assertContains(edit, 'value="Camille"')
        self.assertContains(edit, 'name="newsletter"')
        self.assertContains(edit, 'name="agree_terms"')
        self.assertContains(edit, 'multipart/form-data')
        invalid = self.client.post(edit_url, {'first_name': 'Camille'})
        self.assertContains(invalid, 'errorlist')

    def test_editor_assets(self):
        contact = self.client.get(reverse('contact'))
        self.assertContains(contact, 'django_ckeditor_5/dist/bundle.js', count=1)
        self.assertContains(contact, 'bds/editor.js', count=1)
        self.assertContains(contact, 'bds/contact.css', count=1)
        self.assertContains(contact, 'href="tel:+33673212272"')
        self.assertContains(contact, 'for="id_captcha_1"')
        self.assertContains(contact, 'id="id_captcha_1"')
        user = get_user_model().objects.create_user(username='editor', email='editor@example.org')
        Customer.objects.create(user=user, first_name='Camille', last_name='Test', mail=user.email)
        self.client.force_login(user)
        account = self.client.get(reverse('account'))
        self.assertContains(account, 'django_ckeditor_5/dist/bundle.js', count=1)
        self.assertContains(account, 'id="popup_message"', count=1)
        self.assertNotContains(account, 'ckeditor5-build-classic')

    def test_email_management(self):
        user = get_user_model().objects.create_user(username='mail', email='luc@example.org')
        EmailAddress.objects.create(user=user, email=user.email, primary=True, verified=True)
        other = EmailAddress.objects.create(user=user, email='autre@example.org')
        self.client.force_login(user)
        url = reverse('account_email')
        page = self.client.get(url)
        self.assertTemplateUsed(page, 'account/session.html')
        self.assertContains(page, 'bds/session.css')
        for action in ('add', 'send', 'primary', 'remove'):
            self.assertContains(page, f'name="action_{action}"')
        self.assertContains(page, 'À vérifier')
        self.assertContains(page, 'Vérifiée')
        invalid = self.client.post(url, {'action_add': '', 'email': 'invalide'})
        self.assertContains(invalid, 'errorlist')
        self.client.post(url, {'action_remove': '', 'email': other.email})
        self.assertFalse(EmailAddress.objects.filter(pk=other.pk).exists())
        self.assertTrue(EmailAddress.objects.filter(user=user, primary=True).exists())

    def test_password_change(self):
        user = get_user_model().objects.create_user(
            username='session-change', email='change@example.org', password='old-example-932')
        self.client.force_login(user)
        url = reverse('account_change_password')
        page = self.client.get(url)
        self.assertTemplateUsed(page, 'account/session.html')
        self.assertContains(page, 'bds/session.css')
        self.assertContains(page, 'class="session-password"', count=3)
        self.assertContains(page, reverse('account_reset_password'))
        data = {'password1': 'new-example-3254!', 'password2': 'new-example-3254!'}
        invalid = self.client.post(url, {**data, 'oldpassword': 'incorrect'})
        self.assertContains(invalid, 'errorlist')
        self.assertIn('oldpassword', invalid.context['form'].errors)
        success = self.client.post(url, {**data, 'oldpassword': 'old-example-932'})
        self.assertEqual(success.status_code, 302)
        user.refresh_from_db()
        self.assertTrue(user.check_password(data['password1']))

    def test_password_setup(self):
        user = get_user_model().objects.create_user(username='setup', email='setup@example.org')
        self.client.force_login(user)
        page = self.client.get(reverse('account_change_password'), follow=True)
        self.assertTemplateUsed(page, 'account/session.html')
        self.assertContains(page, 'class="session-password"', count=2)
