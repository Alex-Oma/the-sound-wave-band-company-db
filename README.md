# Sound Wave Band Company DB

This repository contains a Streamlit app to manage a SQLite database for the Sound Wave Band Company as per the assignment brief.

Files in the repository
- `app.py` — Streamlit app (main UI and business logic).
- `database.py` — helper functions that interact with the SQLite database.
- `soundwave.db` — (optional) existing SQLite database file used by the app.
- `requirements.txt` — Python dependencies used by the project.

Overview
- The app provides pages to create/drop tables, insert sample data, view tables, manage bands, musicians, events, performances, and several reporting screens.
- Database operations (create tables, inserts) can be performed from the UI.

Requirements
- Python 3.8+ (recommended).
- pip (Python package installer).

Setup (Windows PowerShell)
1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies from `requirements.txt`:

```powershell
pip install -r requirements.txt
```

Run the Streamlit app (Windows PowerShell)

```powershell
# from the repository root where app.py lives
streamlit run app.py
```

- By default Streamlit serves on http://localhost:8501. The terminal will print the exact local URL.
- If you need to specify a different port, set the `--server.port` flag, for example:

```powershell
streamlit run app.py --server.port 8888
```

Notes and tips
- If you don't have a `soundwave.db` file, use the app's Sidebar → Create tables → "Create Tables Now" to build the database schema. Then use Insert Data to populate sample data.
- If you modify `database.py` or `app.py`, restart the Streamlit app or use the browser refresh. Streamlit typically auto-reloads on file save.
- If you encounter permission errors opening `soundwave.db`, ensure the file is writable by your user or run Streamlit from a directory where you have write permission.

Troubleshooting
- "streamlit: command not found": ensure the virtual environment is activated or that Streamlit is installed globally (pip install streamlit).
- Dependency issues: check `requirements.txt` and reinstall into your active environment.

Enjoy exploring the Sound Wave Band Company app!
