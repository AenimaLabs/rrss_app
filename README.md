# RRSS Bootcamp

Red social tipo Instagram para la comunidad de un bootcamp. MVP construido con Django 6.

## Funcionalidades

- **Feed** — Timeline con posts de usuarios que sigues
- **Explorar** — Posts públicos de toda la comunidad
- **Postear** — Sube imágenes con texto
- **Likes & Comentarios** — Interactúa con los posts
- **Perfiles** — Avatar, bio, cohorte, seguidores, seguidos
- **Seguir / Dejar de seguir** — Arma tu feed personalizado
- **🤫 Lo que callamos en el bootcamp** — Posts anónimos (solo admin ve al autor real)
- **Chat** — Sala global y por cohorte (con autorefresh cada 5s)

## Stack

| Capa | Tecnología |
|------|-----------|
| Backend | Django 6.0 |
| ORM | Django ORM nativo |
| Base de datos | SQLite (dev) / PostgreSQL (prod) |
| Frontend | Django Templates + Bootstrap 5 |
| Auth | `django.contrib.auth` |
| Media | Pillow |

## Requisitos

- Python 3.12+
- pip

## Instalación

```bash
# Clonar el repo
git clone <url-del-repo>
cd rrss

# Crear entorno virtual e instalar dependencias
python3 -m venv .venv
source .venv/bin/activate
pip install django pillow

# Migrar base de datos
python manage.py migrate

# Crear superusuario (opcional, para admin panel)
python manage.py createsuperuser

# Correr servidor de desarrollo
python manage.py runserver
```

## Uso rápido

```bash
source .venv/bin/activate
python manage.py runserver
```

Abrir `http://127.0.0.1:8000/` en el navegador.

### Admin

`http://127.0.0.1:8000/admin/`

Usuario: `admin` / Contraseña: `admin123` (solo en dev)

## Estructura del proyecto

```
rrss/
├── core/                    # App principal
│   ├── models.py            # User, Post, Comment, Follow, Like, Message
│   ├── views.py             # 12 vistas funcionales
│   ├── forms.py             # RegisterForm, PostForm, CommentForm, ProfileForm
│   ├── urls.py              # 13 rutas
│   ├── admin.py             # Configuración del admin panel
│   ├── tests.py             # 43 tests unitarios
│   └── templates/core/      # 10 templates Bootstrap 5
├── rrss/                    # Configuración del proyecto Django
│   ├── settings.py
│   └── urls.py
├── media/                   # Imágenes subidas (avatar, posts)
├── static/                  # Archivos estáticos
├── templates/               # Templates globales
├── PRD.md                   # Documento de requerimientos
├── README.md
├── .gitignore
└── manage.py
```

## Tests

```bash
source .venv/bin/activate
python manage.py test core -v 2
```

43 tests que cubren: modelos, vistas, formularios, autenticación, feed, posts, likes, comentarios, perfiles, follows, sección anónima y chat.

## Roadmap

| Release | Features |
|---------|----------|
| v1.0 (core) | Auth, perfiles, posts, feed, likes, comentarios, follows |
| v1.1 (anon) | Sección anónima "Lo que callamos en el bootcamp" |
| v1.2 (chat) | Chat global y por cohorte con polling |
| v1.3 (polish) | Admin panel, mejora UI, tests |

## Licencia

Uso interno — bootcamp.
