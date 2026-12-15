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

Then open http://127.0.0.1:8000/ in your browser.

Run the tests with:

```powershell
python manage.py test
```

## Progress
- [x] Stage 1: Project setup and Hello page
- [x] Stage 2: Book model
- [ ] Stage 3: Admin panel
- [ ] Stage 4: List and detail pages
- [ ] Stage 5: Add, edit and delete books (forms)
- [ ] Stage 6: Filter and search
- [ ] Stage 7: User accounts
- [ ] Stage 8: Styling and stats
