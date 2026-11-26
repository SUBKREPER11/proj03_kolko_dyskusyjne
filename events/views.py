from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EventForm
from .models import Event


def event_list(request):
    events = Event.objects.select_related('actor')
    paginator = Paginator(events, 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'events/event_list.html', {'page_obj': page_obj})


def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    return render(request, 'events/event_detail.html', {'event': event})


@login_required
def event_create(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.actor = request.user
            event.save()
            messages.success(request, 'Zdarzenie zostało dodane.')
            return redirect('events:event_detail', pk=event.pk)
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'is_new': True})


@login_required
def event_update(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if not event.can_edit(request.user):
        messages.error(request, 'Nie masz uprawnień do edycji tego zdarzenia.')
        return redirect('events:event_detail', pk=event.pk)
    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Zdarzenie zostało zaktualizowane.')
            return redirect('events:event_detail', pk=event.pk)
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {'form': form, 'is_new': False, 'event': event})


@login_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if not event.can_edit(request.user):
        messages.error(request, 'Nie masz uprawnień do usunięcia tego zdarzenia.')
        return redirect('events:event_detail', pk=event.pk)
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Zdarzenie zostało usunięte.')
        return redirect('events:event_list')
    return render(request, 'events/event_confirm_delete.html', {'event': event})
