# Deploying to PythonAnywhere

PythonAnywhere hosting uses SQLite, as the project document allows.

1. Open a **Bash console**:

   ```bash
   git clone https://github.com/kh-ibrahim4/EduLink.git edulink
   cd edulink
   mkvirtualenv edulink --python=python3.11
   pip install -r requirements.txt
   cp .env.example .env
   python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
   ```

2. Edit `.env` (put the printed key inside single quotes):

   ```ini
   SECRET_KEY='<the new key>'
   DEBUG=False
   ALLOWED_HOSTS=<username>.pythonanywhere.com
   DB_ENGINE=sqlite
   ```

3. Prepare the site:

   ```bash
   python manage.py migrate
   python manage.py seed_demo
   python manage.py collectstatic --noinput
   ```

4. In the **Web** tab add a new app with *Manual configuration*, Python 3.11.
   - Source code: `/home/<username>/edulink`
   - Virtualenv: `/home/<username>/.virtualenvs/edulink`
   - Static files: URL `/static/` -> `/home/<username>/edulink/staticfiles`

5. Replace the content of the WSGI configuration file:

   ```python
   import os
   import sys

   path = '/home/<username>/edulink'
   if path not in sys.path:
       sys.path.insert(0, path)

   os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

   from django.core.wsgi import get_wsgi_application

   application = get_wsgi_application()
   ```

6. Press **Reload**, and enable **Force HTTPS**.

To update later: `git pull`, `pip install -r requirements.txt`, `python manage.py migrate`,
`python manage.py collectstatic --noinput`, then **Reload**.
