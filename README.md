# Smart Comments App

A full-stack web application built with Django REST Framework (backend) and React + TypeScript (frontend), containerized with Docker.

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Testing the System](#testing-the-system)
- [Project Structure](#project-structure)
- [Common Commands](#common-commands)
- [Troubleshooting](#troubleshooting)

## 📦 Prerequisites

- **Docker** (version 20.10+) and **Docker Compose** (version 2.0+)
  - [Install Docker](https://docs.docker.com/get-docker/)

**Optional** (for local development without Docker):
- Node.js 18+, Python 3.12+, PostgreSQL 16+

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone https://github.com/mudasir45/smart-comments-app.git
cd smart-comments-app
```

### 2. Create `.env` File

Create a `.env` file in the root directory:

```env
POSTGRES_DB=smartcomments
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=db
BACKEND_PORT=8000
FRONTEND_PORT=3000
VITE_API_URL=http://localhost:8000
SECRET_KEY=django-insecure-%s8am=+@tuaj%g-8!6=7nu7t78etof27882qj4a30&m3t(vf19)
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
```

### 3. Start Services

```bash
docker compose up --build
```

### 4. Run Migrations

In a new terminal:

```bash
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Django Admin**: http://localhost:8000/admin
- **Health Check**: http://localhost:8000/api/health/

## 🧪 Testing the System

To test the comment classification logic, we've provided a comprehensive set of test comments in [`test_comments.md`](test_comments.md). This file contains:

- **Safe Comments**: Examples that should NOT be flagged (polite, normal comments)
- **Flagged Comments**: Examples that SHOULD be flagged, organized by trigger type:
  - Profanity examples
  - Excessive capitalization
  - Spam keywords
  - Multiple violations (high confidence)
  - Repeated characters
  - Excessive links

### Quick Testing Options:

1. **Via Django Admin**:
   - Go to http://localhost:8000/admin/comments/comment/add/
   - Copy comments from `test_comments.md`
   - The flagged status is set automatically based on classification

2. **Via API** (see `test_comments.md` for curl examples):
   ```bash
   curl -X POST http://localhost:8000/api/posts/1/comments/ \
     -H "Content-Type: application/json" \
     -d '{"text": "Great article!", "author": "Alice"}'
   ```

3. **Via Frontend**:
   - Navigate to any post detail page
   - Submit comments through the comment form
   - Check the Moderator View to see flagged comments

For detailed instructions and examples, see [`test_comments.md`](test_comments.md).

## 📁 Project Structure

```
smart-comments-app/
├── backend/          # Django backend
│   ├── comments/     # Comments app
│   ├── smartcomments/# Project settings
│   └── Dockerfile
├── frontend/         # React frontend
│   ├── src/
│   └── Dockerfile
├── docker-compose.yml
└── .env
```

## 📝 Common Commands

### Docker Commands

```bash
# Start services
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down

# Rebuild
docker compose build --no-cache
```

### Django Commands

```bash
# Migrations
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py makemigrations

# Create superuser
docker compose exec backend python manage.py createsuperuser

# Django shell
docker compose exec backend python manage.py shell
```

## 🔧 Troubleshooting

### Port Already in Use

```bash
# Find process using port
lsof -i :3000  # or :8000, :5432

# Change port in docker-compose.yml or kill the process
```

### Database Connection Errors

```bash
# Check database status
docker compose ps
docker compose logs db

# Wait for database to be ready
docker compose up db
```

### Frontend Not Connecting to Backend

1. Verify `VITE_API_URL=http://localhost:8000` in `.env`
2. Check backend is running: `curl http://localhost:8000/api/health/`
3. Check CORS settings in `backend/smartcomments/settings.py`

### Clear Cache and Rebuild

```bash
docker compose down -v
docker compose build --no-cache
docker compose up
```

## 🛠 Technology Stack

**Backend**: Django 6.0.1, Django REST Framework 3.16.1, PostgreSQL 16  
**Frontend**: React 19.2.0, TypeScript 5.9.3, Vite 7.2.4, Axios 1.13.2  
**DevOps**: Docker, Docker Compose

## 📚 Resources

- [Django Docs](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [React Docs](https://react.dev/)
- [Docker Docs](https://docs.docker.com/)

---

**Happy Coding! 🚀**
