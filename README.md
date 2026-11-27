# Cyber Security Base – Project 1

## Overview

This project is a Django-based polling application developed for the Cyber Security Base course.

The application intentionally contains five security vulnerabilities from the OWASP Top 10 (2021). The corresponding fixes are included as commented-out code.

## Installation

### 1. Create a virtual environment

```bash
python -m venv venv
```

### 2. Activate the virtual environment

Windows (Command Prompt):

```cmd
venv\Scripts\activate.bat
```

Linux and macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the secret key

Generate a Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Create a file named `.env` in the same directory as `manage.py`.

Add the generated key:

```dotenv
DJANGO_SECRET_KEY=your_generated_secret_key
```

### 5. Initialize the database

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the application

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/
