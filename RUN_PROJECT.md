# Run the Student Performance Dashboard Project

## Prerequisites
- Python 3.10+ installed and available as `py` on Windows
- Git Bash / PowerShell / Command Prompt
- Internet connection for Python dependency installation

## 1. Create and activate a virtual environment
```powershell
cd C:\Project
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
```

If you are using Command Prompt:
```cmd
cd C:\Project
py -3 -m venv venv
venv\Scripts\activate.bat
```

## 2. Install Python dependencies
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Populate the database (optional but recommended)
If you want the app to use sample data, run the loader script:
```powershell
py -3 scripts\load_data.py
```

This does:
- preprocess `data\raw\student_bigdata.csv`
- create `database\student_performance.db`
- insert subjects, students, scores, attendance, and summary records

## 4. Start the FastAPI backend
```powershell
py -3 -m uvicorn src.backend.main:app --host 0.0.0.0 --port 8000
```

If the command fails because port `8000` is already in use, stop the running process or choose a different port:
```powershell
py -3 -m uvicorn src.backend.main:app --host 0.0.0.0 --port 8001
```

## 5. Open the web UI
In your browser, go to:

- `http://localhost:8000/frontend/index.html`

If you changed the port, use the matching URL, for example:

- `http://localhost:8001/frontend/index.html`

## 6. API documentation
Once the backend is running, you can also open:

- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

## Notes
- The project serves frontend files from `src/frontend`
- The backend is defined in `src/backend/main.py`
- The data loader is `scripts/load_data.py`

If you want, I can also add a shortcut script or a `Makefile` target for these commands.