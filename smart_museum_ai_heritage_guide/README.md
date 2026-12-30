# Smart Museum – AI Heritage Guide

A beginner-friendly Flask prototype for a QR-based museum information website, catalogue excerpt comparison, and an optional Gemini-powered object chatbot.

## Features
- Museum collection homepage and individual object pages.
- A separate QR code for each object.
- Two-source catalogue comparison page.
- Optional Gemini AI comparison and object-aware chatbot.
- Safe fallback behaviour when no API key is configured.

## 1. Install Python
Install Python 3.10 or later. During installation on Windows, select **Add Python to PATH**.

## 2. Open the project
Extract the ZIP file. Open the extracted `smart_museum_ai_heritage_guide` folder in VS Code or Antigravity.

## 3. Open Terminal
In VS Code, select **Terminal → New Terminal**.

## 4. Install the required packages
```bash
pip install -r requirements.txt
```

## 5. Run the website
```bash
python app.py
```
Open this address in your browser:
`http://127.0.0.1:5000`

## 6. Optional Gemini AI setup
The website works in demo mode without an API key. To enable Gemini-powered catalogue comparison and chatbot answers, set an API key in your terminal before starting the app.

PowerShell:
```powershell
$env:GEMINI_API_KEY="paste-your-own-key-here"
python app.py
```

Optional model setting:
```powershell
$env:GEMINI_MODEL="gemini-2.5-flash"
```

Do not share your API key or upload it to GitHub. Use a key obtained by an authorised adult/account holder and follow the provider's terms.

## 7. QR code note
By default, QR codes point to the local website address. They are suitable for local demonstration only and may not open on another person's phone.

For public scanning, deploy the Flask app to a hosting service and set `PUBLIC_BASE_URL` to the public website URL before running the app. Example PowerShell:
```powershell
$env:PUBLIC_BASE_URL="https://your-deployed-site.example"
python app.py
```
Replace the example with your actual deployed URL.

## Important before a real museum demo
The three object records in `app.py` are sample placeholders, not verified history. Replace them with accurate object details and trustworthy museum catalogue references. Never present placeholder data as historical fact.

The offline catalogue comparison is a simple demonstration that keeps the two excerpts separate; it is not a reliable historical fact-checker. Gemini output is also limited to the supplied excerpts and must be reviewed by a human. Cite the actual source title, institution, author (if available), and URL in the final visitor-facing record.

## Main files
- `app.py` – Flask routes, demo object records, optional AI calls.
- `templates/` – website pages.
- `static/style.css` – design.
- `static/app.js` – chatbot interaction.
