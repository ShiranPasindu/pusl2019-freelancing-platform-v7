"""WSGI entry point for PythonAnywhere (and any other WSGI host).

On PythonAnywhere, after creating a free web app:
1. Upload this folder (or clone your GitHub repo) into your home folder.
2. In the Web tab, set the virtualenv to one with the requirements
   installed (`pip install -r requirements.txt` in a Bash console).
3. Open the WSGI configuration file and replace its contents with:

       import sys
       sys.path.insert(0, "/home/<your-username>/<repo-folder>")
       from wsgi import application

   (or just point it at this file if you uploaded it as-is.)
4. Reload the web app. Your link is
   https://<your-username>.pythonanywhere.com

The app needs no SQL Server online: it falls back to the built-in
SQLite demo database, created and seeded automatically on first start.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app as application
