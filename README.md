# VEXRION Contact Manager

A neon-styled terminal contact manager built with Python and Rich.

## Features
- Add, list, search, edit and delete contacts
- Favorites, categories, tags, notes and birthdays
- Search across name, phone, email, category, tags and notes
- Sorting and recently-added contacts
- JSON / CSV import and export
- Create and restore local backups
- Trash bin with contact recovery
- Statistics dashboard
- Local JSON storage (no account or internet connection required)

## Requirements
- Python 3.10+
- Windows PowerShell, CMD, macOS Terminal or Linux shell

## Install
```powershell
py -m pip install -r requirements.txt
```

## Run
```powershell
py main.py
```

If you use a specific Python version:
```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 main.py
```

## Data and privacy
Contacts are stored locally in `data/contacts.json`. Backups are stored in `backups/`.
Do not upload your real personal contact database or backup files to a public GitHub repository.

## Project structure
```text
VEXRION-CONTACT-MANAGER/
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── data/
└── backups/
```

## License
MIT
