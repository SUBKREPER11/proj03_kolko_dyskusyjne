from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Event

User = get_user_model()


class EventCrudTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('jan', 'jan@example.com', 'BardzoTrudne123!')
        self.other = User.objects.create_user('ala', 'ala@example.com', 'BardzoTrudne123!')
        self.staff = User.objects.create_user('mod', 'mod@example.com', 'BardzoTrudne123!', is_staff=True)

    def test_list_is_public(self):
        Event.objects.create(kind=Event.Kind.OTHER, description='Test', actor=self.user)
        response = self.client.get(reverse('events:event_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test')

    def test_detail_is_public(self):
        event = Event.objects.create(kind=Event.Kind.OTHER, description='Szczegoly', actor=self.user)
        response = self.client.get(reverse('events:event_detail', kwargs={'pk': event.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Szczegoly')

    def test_create_requires_login(self):
        response = self.client.get(reverse('events:event_create'))
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('events:event_create')}")

    def test_create_sets_actor_to_current_user(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('events:event_create'), {
            'kind': Event.Kind.OTHER, 'description': 'Nowe zdarzenie',
        })
        event = Event.objects.get(description='Nowe zdarzenie')
        self.assertRedirects(response, reverse('events:event_detail', kwargs={'pk': event.pk}))
        self.assertEqual(event.actor, self.user)

    def test_author_can_update_own_event(self):
        event = Event.objects.create(kind=Event.Kind.OTHER, description='Stara treść', actor=self.user)
        self.client.force_login(self.user)
        response = self.client.post(reverse('events:event_update', kwargs={'pk': event.pk}), {
            'kind': Event.Kind.OTHER, 'description': 'Nowa treść',
        })
        self.assertRedirects(response, reverse('events:event_detail', kwargs={'pk': event.pk}))
        event.refresh_from_db()
        self.assertEqual(event.description, 'Nowa treść')

    def test_other_user_cannot_update(self):
        event = Event.objects.create(kind=Event.Kind.OTHER, description='Stara treść', actor=self.user)
        self.client.force_login(self.other)
        response = self.client.post(reverse('events:event_update', kwargs={'pk': event.pk}), {
            'kind': Event.Kind.OTHER, 'description': 'Nieautoryzowana zmiana',
        })
        self.assertRedirects(response, reverse('events:event_detail', kwargs={'pk': event.pk}))
        event.refresh_from_db()
        self.assertEqual(event.description, 'Stara treść')

    def test_staff_can_delete_any_event(self):
        event = Event.objects.create(kind=Event.Kind.OTHER, description='Do usunięcia', actor=self.user)
        self.client.force_login(self.staff)
        response = self.client.post(reverse('events:event_delete', kwargs={'pk': event.pk}))
        self.assertRedirects(response, reverse('events:event_list'))
        self.assertFalse(Event.objects.filter(pk=event.pk).exists())

    def test_other_user_cannot_delete(self):
        event = Event.objects.create(kind=Event.Kind.OTHER, description='Nie do usunięcia', actor=self.user)
        self.client.force_login(self.other)
        response = self.client.post(reverse('events:event_delete', kwargs={'pk': event.pk}))
        self.assertRedirects(response, reverse('events:event_detail', kwargs={'pk': event.pk}))
        self.assertTrue(Event.objects.filter(pk=event.pk).exists())
