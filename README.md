# Finzy - Personal Finance Tracker

A personal finance tracker built with Flask that helps users manage their income and expenses, set daily spending limits, get AI-powered financial advice, and generate detailed reports.

## Features

- **User Authentication** - Signup/login with hashed passwords
- **Income & Expense Tracking** - Add, edit, delete entries with categories
- **Dashboard** - Summary cards showing income, expenses, balance, daily spending
- **Daily Spending Limit** - Set limits and get warnings if exceeded
- **Reports** - Interactive charts, category breakdowns, date presets, savings rate
- **PDF Export** - Download financial reports as PDF
- **AI Assistant** - AI-powered chatbot for financial advice (Llama 3.3)
- **Dark Mode** - Light/dark theme toggle
- **Responsive Design** - Works on desktop and mobile

## Tech Stack

- Python, Flask, SQLite
- HTML, CSS, JavaScript, Bootstrap 5, Chart.js
- Groq API (for AI assistant)
- fpdf2 (for PDF generation)

## How to Run

### First Time Setup (only once)

```bash
# Step 1: Open terminal and go to project folder
cd Finzy

# Step 2: Create virtual environment
python -m venv .venv

# Step 3: Install all dependencies
.venv\Scripts\pip.exe install -r project\requirements.txt

# Step 4: Create a .env file inside the "project" folder with:
# GROQ_API_KEY=your_groq_api_key
# SECRET_KEY=your_secret_key
```

### Running the App (every time)

```bash
# Step 1: Open terminal and go to project folder
cd Finzy\project

# Step 2: Start the server
..\.venv\Scripts\python.exe app.py

# Step 3: Open Chrome and go to:
# http://127.0.0.1:5000

# Step 4: To stop — press Ctrl+C in the terminal
```

Then open `http://127.0.0.1:5000` in your browser.

## Project Structure

```
project/
├── app.py                  # main Flask app and routes
├── database.py             # database setup
├── ai_service.py           # Gemini AI integration
├── requirements.txt
├── routes/
│   └── auth.py             # login/signup/logout
├── services/
│   ├── finance.py          # dashboard data
│   ├── report.py           # report calculations
│   └── report_pdf.py       # PDF generation
├── templates/              # HTML templates
├── static/                 # CSS and JS files
└── tests/                  # pytest test files
```

## Running Tests

```bash
pytest tests/ -v
```

## License

MIT License
