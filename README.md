# ConsultPy – Project Evaluation Tool

ConsultPy helps you decide whether an investment project is worth it. You enter the initial
investment, the expected annual revenue and costs, and the project's duration; ConsultPy
calculates the key financial indicators, gives a recommendation, and keeps a history of your
past analyses behind a personal login.

Final project for [CS50's Introduction to Programming with Python](https://cs50.harvard.edu/python/) (Harvard University, 2026).

## Features

- **Financial analysis** – annual profit, total profit after the investment, ROI and payback period
  (shown in years and months).
- **Automatic recommendation** – the project is classified from the ROI, from "not attractive yet"
  to "excellent business".
- **User accounts** – sign up and log in with email and password. Passwords are never stored:
  only a salted PBKDF2-SHA256 hash is saved.
- **Personal reports** – every analysis is saved and linked to the account that created it;
  each user sees only their own past projects.
- **Two interfaces** – a web app built with Streamlit and a command-line version.
- **Input validation** – invalid emails, short passwords, non-numeric values and impossible projects
  (no investment, no duration, no profit) are rejected with a clear message.
- **Unit tests** with pytest.

> The interface and the recommendations are written in Portuguese.

## How it works

| Indicator | Formula |
|---|---|
| Annual profit | annual revenue − annual costs |
| Total profit | annual profit × years − initial investment |
| ROI | total profit ÷ initial investment × 100 |
| Payback period | initial investment ÷ annual profit |

| ROI | Recommendation |
|---|---|
| ≥ 100% | Excellent business |
| ≥ 50% | High potential |
| ≥ 25% | Attractive |
| ≥ 10% | Risky – think it through |
| < 10% | Not attractive for now |

Accounts are stored in `users.csv` and analyses in `projects.csv`. Both files are created
automatically the first time they are needed and are never committed to the repository.

## Getting started

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Dbica35/consultpy.git
cd consultpy
pip install -r requirements.txt
```

Web app:

```bash
streamlit run app.py
```

Command-line version:

```bash
python final_project.py
```

Tests:

```bash
pytest
```

## Project structure

| File | Purpose |
|---|---|
| `final_project.py` | Financial calculations, accounts and login, saving/loading projects, command-line menu |
| `app.py` | Streamlit web interface |
| `test_final_project.py` | pytest unit tests |
| `requirements.txt` | Dependencies |

## Author

Diogo Oliveira – Electrical and Computer Engineering student at Instituto Superior Técnico,
University of Lisbon.
