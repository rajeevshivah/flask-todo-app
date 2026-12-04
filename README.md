# Class Task Board

A small Flask to-do app used to learn Git branching and deployment.

## Run locally

```bash
python -m venv venv
# Windows: venv\Scripts\activate    |   Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Run tests

```bash
pytest -v
```

## Deploy (Render)

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Branch: `main`
