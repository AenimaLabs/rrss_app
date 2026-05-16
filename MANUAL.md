# Manual paso a paso — RRSS Bootcamp

Creación de una red social tipo Instagram con Django 6, desde cero.

---

## Índice

1. [Requisitos previos](#1-requisitos-previos)
2. [Crear entorno virtual e instalar Django](#2-crear-entorno-virtual-e-instalar-django)
3. [Crear proyecto y app](#3-crear-proyecto-y-app)
4. [Configurar settings](#4-configurar-settings)
5. [Crear modelo de Usuario personalizado](#5-crear-modelo-de-usuario-personalizado)
6. [Crear modelos restantes (Post, Comment, Follow, Like, Message)](#6-crear-modelos-restantes)
7. [Registrar modelos en admin](#7-registrar-modelos-en-admin)
8. [Migrar base de datos](#8-migrar-base-de-datos)
9. [Crear superusuario](#9-crear-superusuario)
10. [Crear formularios](#10-crear-formularios)
11. [Crear vistas](#11-crear-vistas)
12. [Configurar URLs](#12-configurar-urls)
13. [Crear templates con Bootstrap 5](#13-crear-templates-con-bootstrap-5)
14. [Agregar archivos estáticos y media](#14-agregar-archivos-estáticos-y-media)
15. [Escribir tests](#15-escribir-tests)
16. [Correr el servidor](#16-correr-el-servidor)

---

## 1. Requisitos previos

- Python 3.12+
- pip

Verificar versiones:

```bash
python3 --version
pip --version
```

## 2. Crear entorno virtual e instalar Django

```bash
mkdir rrss
cd rrss
python3 -m venv .venv
source .venv/bin/activate
pip install django pillow
```

Esto instala:
- **Django 6.0.5** — framework web
- **Pillow 12.2.0** — librería para procesar imágenes

## 3. Crear proyecto y app

```bash
django-admin startproject rrss .
python manage.py startapp core
```

Estructura generada:

```
rrss/
├── manage.py
├── rrss/              # Config del proyecto
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── core/              # App principal
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    └── views.py
```

## 4. Configurar settings

Archivo: `rrss/settings.py`

### 4.1 Agregar app core a INSTALLED_APPS

```python
INSTALLED_APPS = [
    ...
    'core',
]
```

### 4.2 Configurar templates globales

```python
TEMPLATES = [
    {
        ...
        'DIRS': [BASE_DIR / 'templates'],
        ...
    },
]
```

### 4.3 Configurar idioma y zona horaria

```python
LANGUAGE_CODE = 'es-es'
TIME_ZONE = 'America/Santiago'
```

### 4.4 Configurar archivos estáticos y media

```python
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

### 4.5 Configurar modelo de usuario y redirecciones

```python
AUTH_USER_MODEL = 'core.User'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'feed'
LOGOUT_REDIRECT_URL = 'login'
```

## 5. Crear modelo de Usuario personalizado

Archivo: `core/models.py`

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    cohort = models.CharField(max_length=50)
    bootcamp_name = models.CharField(max_length=100)

    def __str__(self):
        return self.username
```

## 6. Crear modelos restantes

En el mismo `core/models.py`:

### Post

```python
class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    image = models.ImageField(upload_to='posts/')
    caption = models.TextField(blank=True)
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
```

### Comment

```python
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
```

### Follow

```python
class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    followed = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')

    class Meta:
        unique_together = ('follower', 'followed')
```

### Like

```python
class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')

    class Meta:
        unique_together = ('user', 'post')
```

### Message

```python
class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    room = models.CharField(max_length=50)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
```

## 7. Registrar modelos en admin

Archivo: `core/admin.py`

```python
from django.contrib import admin
from .models import User, Post, Comment, Follow, Like, Message

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'cohort', 'bootcamp_name']
    search_fields = ['username', 'email', 'cohort']

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'is_anonymous', 'created_at']
    list_filter = ['is_anonymous']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['id', 'author', 'post', 'created_at']

@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['follower', 'followed']

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'post']

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'room', 'created_at']
```

## 8. Migrar base de datos

```bash
python manage.py makemigrations
python manage.py migrate
```

Esto crea las tablas en `db.sqlite3` para todos los modelos.

## 9. Crear superusuario

```bash
python manage.py createsuperuser
```

O de forma automática:

```bash
echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@bootcamp.cl', 'admin123')" | python manage.py shell
```

Usuario: `admin` / Contraseña: `admin123`

## 10. Crear formularios

Archivo: `core/forms.py`

### RegisterForm

```python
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
```

### ProfileForm

```python
class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['avatar', 'bio', 'cohort', 'bootcamp_name']
```

### PostForm

```python
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['image', 'caption']
        widgets = {
            'caption': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Escribe algo...'}),
        }
```

### CommentForm

```python
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.TextInput(attrs={'placeholder': 'Escribe un comentario...'}),
        }
```

## 11. Crear vistas

Archivo: `core/views.py`

Vistas implementadas (12 en total):

| Vista | Método | Descripción |
|-------|--------|-------------|
| `register()` | GET/POST | Registro de nuevo usuario |
| `feed()` | GET | Timeline con posts de seguidos |
| `explore()` | GET | Posts públicos de todos |
| `post_create()` | GET/POST | Crear nuevo post |
| `post_detail()` | GET/POST | Ver post + comentar |
| `like_toggle()` | POST | Dar/quitar like |
| `profile()` | GET | Perfil público |
| `profile_edit()` | GET/POST | Editar perfil propio |
| `follow_toggle()` | GET | Seguir/dejar de seguir |
| `anonymous_feed()` | GET/POST | Feed anónimo |
| `chat_global()` | GET/POST | Chat global |
| `chat_cohort()` | GET/POST | Chat por cohorte |

Patrón usado en todas: **Function-Based Views** con decorador `@login_required` donde se requiere autenticación.

## 12. Configurar URLs

### Archivo: `rrss/urls.py`

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### Archivo: `core/urls.py`

```python
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.feed, name='feed'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        template_name='core/login.html',
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('explore/', views.explore, name='explore'),
    path('post/new/', views.post_create, name='post_create'),
    path('post/<int:post_id>/', views.post_detail, name='post_detail'),
    path('post/<int:post_id>/like/', views.like_toggle, name='like_toggle'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('follow/<str:username>/', views.follow_toggle, name='follow_toggle'),
    path('anonymous/', views.anonymous_feed, name='anonymous_feed'),
    path('chat/', views.chat_global, name='chat_global'),
    path('chat/<str:cohort>/', views.chat_cohort, name='chat_cohort'),
]
```

**Nota:** `profile/edit/` va ANTES de `profile/<str:username>/` para evitar que Django capture "edit" como username.

## 13. Crear templates con Bootstrap 5

Se crearon 10 templates dentro de `core/templates/core/`:

| Template | Descripción |
|----------|-------------|
| `base.html` | Layout base con navbar Bootstrap 5 |
| `register.html` | Formulario de registro |
| `login.html` | Formulario de login |
| `feed.html` | Timeline principal |
| `explore.html` | Explorar posts |
| `post_form.html` | Crear nuevo post |
| `post_detail.html` | Ver post + comentarios |
| `profile.html` | Perfil público |
| `profile_edit.html` | Editar perfil |
| `anonymous_feed.html` | Feed anónimo |
| `chat.html` | Chat global/cohorte |

Todas heredan de `base.html` que incluye:
- Bootstrap 5 CSS/JS via CDN
- Navbar responsivo con navegación completa
- Bloques `{% block title %}` y `{% block content %}`

### Chat con polling

El chat usa autorefresh vía JavaScript:

```html
<script>
    setTimeout(function() { location.reload(); }, 5000);
</script>
```

Esto recarga la página cada 5 segundos para simular mensajes en tiempo real. En una v2 se migraría a Django Channels + WebSockets.

## 14. Agregar archivos estáticos y media

```bash
mkdir static media templates
```

- `static/` — archivos estáticos (CSS/JS locales si se necesitan)
- `media/` — imágenes subidas por usuarios (avatars, posts)
- `templates/` — templates globales (opcional)

## 15. Escribir tests

Archivo: `core/tests.py`

43 tests organizados en 16 clases:

| Clase de test | Tests | Lo que cubre |
|---------------|-------|-------------|
| `UserModelTest` | 2 | Creación de usuario, __str__ |
| `PostModelTest` | 3 | Creación, ordering, __str__ |
| `CommentModelTest` | 1 | Creación, __str__ |
| `FollowModelTest` | 3 | Creación, unique_together, reverse relations |
| `LikeModelTest` | 2 | Unique, __str__ |
| `MessageModelTest` | 2 | Creación, ordering |
| `RegisterViewTest` | 3 | GET, POST exitoso, POST fallido |
| `LoginLogoutTest` | 3 | GET login, POST éxito, POST fail |
| `FeedViewTest` | 4 | Posts visibles, anónimos ocultos, seguidos, vacío |
| `PostCreateViewTest` | 3 | Redirect sin auth, GET, POST |
| `PostDetailViewTest` | 2 | Muestra post+comentarios, 404 |
| `LikeToggleTest` | 2 | Agregar like, remover like |
| `ProfileViewTest` | 2 | Muestra info, 404 |
| `FollowToggleTest` | 3 | Seguir, dejar de seguir, auto-follow |
| `AnonymousFeedTest` | 2 | Muestra posts anónimos, oculta autor |
| `ChatViewTest` | 3 | Requiere login, enviar mensaje, cohorte |
| `ProfileEditTest` | 2 | GET form, POST actualizar |
| `ExploreViewTest` | 1 | Muestra posts públicos |

### Patrones usados en tests

- `setUp()` para crear datos de prueba reutilizables
- `SimpleUploadedFile` + `Pillow` para simular imágenes
- `force_login()` para autenticar en tests de vistas
- `assertContains` / `assertRedirects` / `assertTemplateUsed`
- `HTTP_REFERER` para simular redirect posterior a like

### Ejecutar tests

```bash
python manage.py test core -v 2
```

## 16. Correr el servidor

```bash
source .venv/bin/activate
python manage.py runserver
```

Luego abrir `http://127.0.0.1:8000/` en el navegador.

---

## Resumen de archivos creados/modificados

```
rrss/
├── .gitignore
├── PRD.md
├── README.md
├── MANUAL.md              ← este archivo
├── manage.py
├── db.sqlite3
├── media/
├── static/
├── templates/
├── rrss/
│   ├── __init__.py
│   ├── settings.py        ← modificado
│   ├── urls.py            ← modificado
│   ├── wsgi.py
│   └── asgi.py
└── core/
    ├── __init__.py
    ├── admin.py           ← creado
    ├── apps.py
    ├── forms.py           ← creado
    ├── models.py          ← creado
    ├── tests.py           ← creado
    ├── urls.py            ← creado
    ├── views.py           ← creado
    └── templates/
        └── core/
            ├── base.html
            ├── login.html
            ├── register.html
            ├── feed.html
            ├── explore.html
            ├── post_form.html
            ├── post_detail.html
            ├── profile.html
            ├── profile_edit.html
            ├── anonymous_feed.html
            └── chat.html
```

---

## Comandos clave (resumen)

```bash
# Entorno
python3 -m venv .venv
source .venv/bin/activate
pip install django pillow

# Proyecto
django-admin startproject rrss .
python manage.py startapp core

# Base de datos
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

# Servidor
python manage.py runserver

# Tests
python manage.py test core -v 2
```
