from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Customer, Documents, MyProject, Ticket


class PortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.user = users.create_user(username='alice')
        cls.owner = Customer.objects.create(user=cls.user, first_name='Alice')
        cls.other = Customer.objects.create(user=users.create_user(username='other'))
        cls.project = MyProject.objects.create(user=cls.owner, project_name='Portail')
        cls.foreign = MyProject.objects.create(user=cls.other, project_name='Privé')
        Documents.objects.create(user=cls.owner, document='documents/client.pdf')
        Documents.objects.create(user=cls.other, document='documents/prive.pdf')

    def setUp(self):
        self.client.force_login(self.user)
        self.url = reverse('account')

    def test_sections_and_project(self):
        for section in ('overview', 'projects', 'tickets', 'documents', 'new', 'profile'):
            page = self.client.get(self.url, {'section': section})
            self.assertEqual(page.status_code, 200)
            self.assertNotContains(page, 'Privé')
            self.assertNotContains(page, 'prive.pdf')
        self.assertContains(self.client.get(self.url, {'section': 'documents'}), 'client.pdf')
        page = self.client.get(reverse('details_my_project', args=[self.project.pk]))
        self.assertContains(page, 'client.pdf')
        self.assertContains(page, '?section=new&amp;project=' + str(self.project.pk))
        self.assertNotContains(page, 'prive.pdf')
        self.assertEqual(self.client.get(reverse('details_my_project', args=[self.foreign.pk])).status_code, 404)

    def test_ticket_project_and_redirect(self):
        page = self.client.get(self.url, {'section': 'new', 'project': self.project.pk})
        self.assertContains(page, f'<option value="{self.project.pk}" selected>Portail</option>', html=True)
        data = dict(title='Demande', description='Une question', ticket_type=Ticket.SUPPORT,
                    priority=Ticket.MEDIUM, project=self.foreign.pk)
        invalid = self.client.post(self.url, data)
        self.assertEqual(invalid.context['section'], 'new')
        self.assertIn('project', invalid.context['form'].errors)
        self.assertFalse(Ticket.objects.exists())
        data['project'] = self.project.pk
        response = self.client.post(self.url, data)
        ticket = Ticket.objects.get(customer=self.owner, project=self.project)
        self.assertRedirects(response, reverse('customer:tickets_details', args=[ticket.pk]))
        self.assertContains(self.client.get(response.url), '?section=tickets')
