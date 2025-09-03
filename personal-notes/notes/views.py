from django.shortcuts import render

# Create your views here.
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .models import Note

class NoteListView(LoginRequiredMixin, ListView):
    model = Note
    context_object_name = 'notes'
    template_name = 'notes/note_list.html'

    def get_queryset(self):
        qs = Note.objects.all()
        # Superuser sees all notes; normal users see only their own
        if self.request.user.is_superuser:
            return qs
        return qs.filter(owner=self.request.user)

class NoteDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Note
    template_name = 'notes/note_detail.html'

    def test_func(self):
        obj = self.get_object()
        # Admin can view any; user can view only their own
        return self.request.user.is_superuser or obj.owner == self.request.user

class NoteCreateView(LoginRequiredMixin, CreateView):
    model = Note
    fields = ['title', 'content']
    template_name = 'notes/note_form.html'
    success_url = reverse_lazy('note-list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

class NoteUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Note
    fields = ['title', 'content']
    template_name = 'notes/note_form.html'
    success_url = reverse_lazy('note-list')

    def test_func(self):
        obj = self.get_object()
        # Users can update only their own notes (even superuser blocked here by spec)
        return obj.owner == self.request.user

class NoteDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Note
    template_name = 'notes/note_confirm_delete.html'
    success_url = reverse_lazy('note-list')

    def test_func(self):
        obj = self.get_object()
        # Users can delete only their own notes
        return obj.owner == self.request.user
