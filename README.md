# Book-tracker
Helps to Track the read books and the books to read in the future.

A Django learning project, built step by step.

## Run it on your computer (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser, sign up, and start adding books.
Each user sees only their own books.

To use the admin panel at http://127.0.0.1:8000/admin/, first create your own admin account:

```powershell
python manage.py createsuperuser
```

Run the tests with:

```powershell
python manage.py test
```

## Progress
- [x] Stage 1: Project setup and Hello page
- [x] Stage 2: Book model
- [x] Stage 3: Admin panel
- [x] Stage 4: List and detail pages
- [x] Stage 5: Add, edit and delete books (forms)
- [x] Stage 6: Filter and search
- [x] Stage 7: User accounts
- [ ] Stage 8: Styling and stats
