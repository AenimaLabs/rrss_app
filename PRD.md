# PRD: Red Social Bootcamp (RRSS)

## 1. Resumen
MVP de red social tipo Instagram para un bootcamp. Los estudiantes pueden postear fotos, seguirse, comentar, chatear y publicar anónimamente en "Lo que callamos en el bootcamp".

## 2. Objetivo
Crear un espacio privado para la comunidad del bootcamp donde compartir experiencias, recursos, y desahogarse de forma anónima.

## 3. Stack Técnico
- **Backend:** Django (>=6.0) + SQLite (dev) / PostgreSQL (prod)
- **ORM:** Django ORM nativo
- **Frontend:** Django Templates + Bootstrap 5
- **Auth:** `django.contrib.auth`
- **Media:** `django.core.files` + `Pillow`
- **Realtime Chat:** Polling v1 (Django Channels + WebSockets en v2)
- **No REST API** — todo vía views tradicionales (MVP)

## 4. Roles
| Rol | Descripción |
|-----|-------------|
| Visitante | No autenticado — solo ve login/register |
| Estudiante | Autenticado — puede postear, seguir, comentar, chatear |
| Admin | Django staff — modera contenido anónimo |

## 5. Funcionalidades (MVP)

### 5.1 Auth
- Registro con email, nombre de bootcamp, cohorte, contraseña
- Login / Logout
- Perfil con foto de avatar, bio, cohorte

### 5.2 Feed principal
- Timeline de posts de usuarios a los que sigo (más recientes primero)
- Posts con imagen, descripción, fecha, autor
- Botón de like (corazón)

### 5.3 Postear
- Subir imagen + texto opcional
- Solo usuarios autenticados

### 5.4 Comentar
- Comentarios en posts con autor y fecha
- Solo autenticados

### 5.5 Seguir/Dejar de seguir
- Botón seguir/dejar de seguir en perfil ajeno
- Feed muestra posts de seguidos

### 5.6 "Lo que callamos en el bootcamp"
- Sección especial donde los posts son **anónimos**
- Admin ve el autor real en admin panel
- Resto del mundo ve "Anónimo"
- Misma mecánica: imagen + texto, comentarios anónimos también

### 5.7 Chat (v1 - polling)
- Chat global o por sala (cohorte)
- Mensajes de texto, sin imagen
- Orden cronológico, polling cada 5s
- En v2 migrar a Django Channels + WebSockets

### 5.8 Perfiles
- Página de perfil público: avatar, bio, cohorte, posts del usuario
- Estadísticas: seguidores, seguidos, posts

## 6. Modelos de Datos

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    cohort = models.CharField(max_length=50)  # ej: "FS-042024"
    bootcamp_name = models.CharField(max_length=100)

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    image = models.ImageField(upload_to='posts/')
    caption = models.TextField(blank=True)
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    followed = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')

    class Meta:
        unique_together = ('follower', 'followed')

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')

    class Meta:
        unique_together = ('user', 'post')

class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    room = models.CharField(max_length=50)  # "global" o "cohort-{slug}"
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
```

## 7. Pages / URLs

| URL | Vista | Descripción |
|-----|-------|-------------|
| `/` | Feed principal | Posts de seguidos |
| `/register/` | Registro | |
| `/login/` | Login | |
| `/logout/` | Logout | |
| `/profile/<username>/` | Perfil público | |
| `/profile/edit/` | Editar perfil | |
| `/post/new/` | Crear post | |
| `/post/<id>/` | Detalle + comentarios | |
| `/post/<id>/like/` | Like toggle | |
| `/explore/` | Explorar posts recientes (todos) | |
| `/anonymous/` | "Lo que callamos en el bootcamp" | |
| `/chat/` | Chat global | |
| `/chat/<cohort>/` | Chat por cohorte | |

## 8. MVP Priorización (por release)

| Release | Features |
|---------|----------|
| **v1.0 (core)** | Auth, perfiles, postear con imágenes, feed + explorar, likes, comentarios, seguir usuarios |
| **v1.1 (anon)** | Sección anónima "Lo que callamos en el bootcamp" |
| **v1.2 (chat)** | Chat con polling |
| **v1.3 (polish)** | Admin panel, mejora UI, notificaciones básicas |

## 9. No entra en MVP
- Stories / Reels
- Notificaciones push
- WebSockets real-time (v2)
- Aplicación móvil nativa
- Hashtags / menciones
- Algoritmo de recomendación
- Direct Messages 1:1 (solo salas por ahora)

## 10. Criterios de Éxito
1. Registro y login funcionales
2. Usuario puede postear imagen con texto
3. Feed muestra posts de seguidos en orden inverso
4. Likes y comentarios funcionan
5. Sección anónima oculta autor real al público
6. Chat permite enviar y recibir mensajes
7. Proyecto corre con `python manage.py runserver`
