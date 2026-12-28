# SmartBook

SmartBook is a multi-business service booking and queue-management SaaS platform.

## Technology

- React, TypeScript, Vite, Tailwind CSS
- Django, Django REST Framework, Django Channels
- PostgreSQL and Redis
- JWT authentication

## Backend setup

```bash
cd backend
cp .env.example .env
python3 -m venv ../.venv
../.venv/bin/pip install -r requirements.txt
../.venv/bin/python manage.py migrate
../.venv/bin/python manage.py createsuperuser
../.venv/bin/python manage.py runserver
```

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```
