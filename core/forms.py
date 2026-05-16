from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Post, Comment


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    cohort = forms.CharField(max_length=50, label='Cohorte (ej: FS-042024)')
    bootcamp_name = forms.CharField(max_length=100, label='Nombre del Bootcamp')

    class Meta:
        model = User
        fields = ['username', 'email', 'cohort', 'bootcamp_name',
                  'password1', 'password2']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['avatar', 'bio', 'cohort', 'bootcamp_name']


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['image', 'caption']
        widgets = {
            'caption': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Escribe algo...'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.TextInput(attrs={'placeholder': 'Escribe un comentario...'}),
        }
