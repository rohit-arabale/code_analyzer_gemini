# CodeLens - AI Code Analyzer (Google Gemini Edition)

A beginner-friendly Streamlit web app powered by Google Gemini AI that:

- Explains your code in plain English
- Highlights the key logic step by step
- Suggests improvements to make it better

## Files

```text
code_analyzer_gemini/
+-- app.py
+-- requirements.txt
+-- .env
```

## Setup

### 1. Install Python

Install Python 3.10 or newer from https://python.org/downloads.

On Windows, check "Add Python to PATH" during installation.

Verify Python:

```bash
python --version
```

### 2. Get a Google Gemini API key

1. Go to https://aistudio.google.com/app/apikey
2. Sign in with your Google account.
3. Click "Create API Key".
4. Copy the key.

### 3. Create `.env`

Create a file named `.env` in this folder:

```env
GEMINI_API_KEY=your_key_here
```

Optionally choose a model:

```env
GEMINI_MODEL=gemini-2.5-flash
```

If that model is unavailable for your account or region, the app automatically tries `gemini-2.0-flash`.

### 4. Install packages

```bash
python -m pip install -r requirements.txt
```

### 5. Run the app

```bash
python -m streamlit run app.py
```

Open the app at http://localhost:8501.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `streamlit: command not found` | Run `python -m streamlit run app.py` instead. |
| `ModuleNotFoundError` | Run `python -m pip install -r requirements.txt`. |
| Invalid API key | Check the value of `GEMINI_API_KEY` in `.env`. |
| Model not found | Use `GEMINI_MODEL=gemini-2.5-flash` or leave `GEMINI_MODEL` unset. |
| Browser does not open | Go to http://localhost:8501 manually. |
| Port already in use | Run `python -m streamlit run app.py --server.port 8502`. |
