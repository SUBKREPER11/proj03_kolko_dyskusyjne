from django.conf import settings
from django.db import models
from django.urls import reverse


class Event(models.Model):
    """Wpis w logu zdarzen systemu (np. rejestracja, post, akcja moderacyjna)."""

    class Kind(models.TextChoices):
        USER_REGISTERED = 'user_registered', 'Rejestracja uzytkownika'
        THREAD_CREATED = 'thread_created', 'Utworzenie wątku'
        POST_CREATED = 'post_created', 'Utworzenie postu'
        MOD_ACTION = 'mod_action', 'Akcja moderacyjna'
        OTHER = 'other', 'Inne'

    kind = models.CharField('typ', max_length=20, choices=Kind.choices, default=Kind.OTHER)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='events', verbose_name='wywolujacy',
    )
    description = models.CharField('opis', max_length=255)

    created_at = models.DateTimeField('utworzono', auto_now_add=True)
    updated_at = models.DateTimeField('edytowano', auto_now=True)

    class Meta:
        verbose_name = 'zdarzenie'
        verbose_name_plural = 'zdarzenia'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_kind_display()}: {self.description}'

    def get_absolute_url(self):
        return reverse('events:event_detail', kwargs={'pk': self.pk})

    def can_edit(self, user):
        return user.is_authenticated and (user.is_staff or user == self.actor)
