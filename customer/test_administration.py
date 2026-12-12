from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Customer, MyProject, Ticket
from .views import ADMIN_SECTIONS


class AdministrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.manager = users.create_superuser(username='gestion', email='admin@example.org', password='example-test')
        cls.client_user = users.create_user(username='client', email='client@example.org')
        cls.customer = Customer.objects.create(user=cls.client_user, first_name='Camille', last_name='Martin',
                                               mail=cls.client_user.email, phone='0600000000', address='Aoste')
        for n in range(6):
            cls.project = MyProject.objects.create(user=cls.customer, project_name=f'Projet {n}',
                project_type=MyProject.APP, status=MyProject.ON_HOLD_BDS)

    def setUp(self):
        self.client.force_login(self.manager)
        self.url = reverse('customer:administration')

    def test_dashboard_and_sections(self):
        dashboard = self.client.get(self.url)
        self.assertEqual(dashboard.context['projects_count'], 6)
        self.assertEqual(len(dashboard.context['projects']), 5)
        for key in ADMIN_SECTIONS:
            with self.subTest(section=key):
                full = self.client.get(self.url, {'section': key})
                self.assertContains(full, 'id="adminContent"', count=1)
                partial = self.client.get(self.url, {'section': key}, HTTP_HX_REQUEST='true')
                self.assertNotContains(partial, 'id="adminContent"')
                self.assertContains(partial, 'class="content-section')
        self.assertContains(self.client.get(reverse('customer:members_table'), {'q': 'Camille'}), 'Martin')

    def test_admin_only(self):
        self.client.force_login(self.client_user)
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.assertEqual(self.client.get(reverse('customer:tickets_partial')).status_code, 302)

    def test_ticket_and_validation(self):
        url = reverse('customer:tickets_partial')
        self.assertFalse(self.client.get(url).context['ticket_form'].is_bound)
        data = dict(customer=self.customer.pk, project=self.project.pk, title='Assistance',
                    description='Question sur la livraison', ticket_type=Ticket.SUPPORT, priority=Ticket.MEDIUM)
        invalid = self.client.post(url, {**data, 'title': ''})
        self.assertContains(invalid, 'data-invalid')
        self.assertRedirects(self.client.post(url, data), self.url+'?section=tickets')
        self.assertEqual(Ticket.objects.get().customer, self.customer)
        self.assertContains(self.client.get(reverse('customer:tickets_details', args=[Ticket.objects.get().pk])), 'Conversation')

    def test_forms(self):
        self.client.logout()
        for route in ['account_signup','account_reset_password','your-project','contact']:
            with self.subTest(route=route):
                self.assertContains(self.client.get(reverse(route)), '<form')
        self.client.force_login(self.manager)
        for route, obj in [('details_project', self.project), ('project_edit', self.project),
                           ('details_client_admin', self.customer), ('edit_members', self.customer)]:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(reverse('customer:'+route, args=[obj.pk])).status_code, 200)

    def test_ticket_replies(self):
        ticket = Ticket.objects.create(customer=self.customer, title='Support', description='Aide')
        url = reverse('customer:add_ticket_message', args=[ticket.pk])
        for message in ('Première réponse', 'Deuxième réponse'):
            response = self.client.post(url, {'message': message}, HTTP_HX_REQUEST='true')
            self.assertContains(response, message)
            self.assertContains(response, 'hx-swap="innerHTML"')
        self.assertEqual(ticket.messages.count(), 2)

    def test_document_views(self):
        from .models import Documents

        doc = Documents.objects.create(user=self.customer, document_name=Documents.BILL,
                                       document_description='Test facture', document='documents/test.pdf')
        self.assertContains(self.client.get(self.url, {'section': 'documents'}), 'Test facture')
        self.assertContains(self.client.get(reverse('customer:details_project', args=[self.project.pk])), 'Test facture')
        edit = reverse('customer:edit_documents_clients_partial', args=[doc.pk])
        self.assertContains(self.client.get(edit), 'Modifier le document')
        self.assertRedirects(self.client.post(reverse('customer:delete_document', args=[doc.pk]),
                                              {'project': self.project.pk}),
                             reverse('customer:details_project', args=[self.project.pk]))

    def test_other_client_cannot_access_ticket(self):
        ticket = Ticket.objects.create(customer=self.customer, title='Support', description='Aide')
        other = get_user_model().objects.create_user(username='other')
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse('customer:tickets_details', args=[ticket.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('customer:add_ticket_message', args=[ticket.pk]),
                                          {'message': 'Test'}).status_code, 404)

    def test_return_to_account(self):
        self.client.logout()
        url = reverse('customer:add_profil_customer')
        self.assertRedirects(self.client.get(url), reverse('account_login') + '?next=' + url)
        self.client.force_login(self.client_user)
        ticket = Ticket.objects.create(customer=self.customer, title='Support', description='Aide')
        self.assertRedirects(self.client.post(reverse('customer:delete_ticket', args=[ticket.pk])),
                             reverse('account'))

    def test_quote_modal_formats_message(self):
        from yourproject.models import Question

        quote = Question.objects.create(
            author='Camille', description='<p>TEST</p><p><strong>Projet</strong></p>'
            '<script>badQuote()</script><img src="x" onerror="badQuote()">',
        )
        url = reverse('customer:devis_details_partial', args=[quote.pk])
        response = self.client.get(url, HTTP_HX_REQUEST='true')
        self.assertContains(response, '<p>TEST</p>')
        self.assertNotContains(response, '&lt;p&gt;')
        self.assertContains(response, '<strong>Projet</strong>')
        self.assertNotContains(response, 'badQuote')
        quote.description = 'Ligne 1\nLigne 2'
        quote.save()
        self.assertContains(self.client.get(url), 'Ligne 1<br>Ligne 2')
