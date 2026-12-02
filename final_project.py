#CSV é um ficheiro usado para guardar dados numa tabela
import csv
import hashlib
import hmac
import os
import re
from getpass import getpass
from pathlib import Path

# Os ficheiros ficam sempre na pasta do projeto, venha o programa de onde vier
DATA_DIR = Path(__file__).parent
PROJECTS_FILE = DATA_DIR / "projects.csv"
USERS_FILE = DATA_DIR / "users.csv"

PROJECT_COLUMNS = [
    "email",
    "name",
    "currency",
    "investment",
    "revenue",
    "costs",
    "years",
    "annual_profit",
    "total_profit",
    "roi",
    "payback",
    "recommendation"
]

USER_COLUMNS = ["email", "salt", "password_hash"]

MIN_PASSWORD_LENGTH = 8
HASH_ITERATIONS = 200_000


def annual_profit(revenue, costs):
    return revenue - costs

def total_profit(annual, years, investment):
    return annual * years - investment

def roi(total, investment):
    return (total / investment) * 100

def roi_classification(roi_value):
    if roi_value >= 100:
        return "A pergunta é, porque é que já não tinhas começado? Negócio íncrivel!"
    elif roi_value >= 50:
        return "A ideia tem bastante potencial, dá-lhe uma oportunidade!"
    elif roi_value >= 25:
        return "É uma ideia atrativa, se estiveres confiante avança!"
    elif roi_value >= 10:
        return "Tem os seus riscos, pensa bem se vale a pena."
    else:
        return "Não desistas! Mas de momento não parece ser um negócio atrativo."

def payback(investment, annual):
    return investment / annual

def format_payback(payback_value):
    years = int(payback_value)
    months = round((payback_value - years) * 12) #anos vêm em decimal (3.2)

    if months == 12:
        years += 1
        months = 0

    return f"{years} anos e {months} meses"


# ---------------------------------------------------------------- contas

def normalize_email(email):
    return email.strip().lower()


def valid_email(email):
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalize_email(email)) is not None


def hash_password(password, salt=None):
    # o salt é aleatório para cada conta: duas passwords iguais dão hashes diferentes
    if salt is None:
        salt = os.urandom(16).hex()
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), HASH_ITERATIONS
    ).hex()
    return salt, password_hash


def find_user(email, users_file=USERS_FILE):
    email = normalize_email(email)
    try:
        with open(users_file, encoding="utf-8", newline="") as file:
            for user in csv.DictReader(file):
                if user["email"] == email:
                    return user
    except FileNotFoundError:
        pass
    return None


def register_user(email, password, users_file=USERS_FILE):
    """Cria uma conta. Devolve uma mensagem de erro, ou None se correu bem."""
    email = normalize_email(email)

    if not valid_email(email):
        return "Email inválido."
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"A password tem de ter pelo menos {MIN_PASSWORD_LENGTH} caracteres."
    if find_user(email, users_file):
        return "Já existe uma conta com esse email."

    salt, password_hash = hash_password(password)

    with open(users_file, "a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=USER_COLUMNS)
        if file.tell() == 0:
            writer.writeheader()
        writer.writerow({"email": email, "salt": salt, "password_hash": password_hash})

    return None


def check_login(email, password, users_file=USERS_FILE):
    user = find_user(email, users_file)
    if user is None:
        return False
    _, password_hash = hash_password(password, user["salt"])
    return hmac.compare_digest(password_hash, user["password_hash"])


# ---------------------------------------------------------------- projetos

def _upgrade_projects_file(projects_file):
    # ficheiros antigos não tinham a coluna "email": acrescenta-a (vazia) às linhas antigas
    try:
        with open(projects_file, encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None or "email" in reader.fieldnames:
                return
            rows = list(reader)
    except FileNotFoundError:
        return

    with open(projects_file, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=PROJECT_COLUMNS)
        writer.writeheader()
        for row in rows:
            row["email"] = ""
            writer.writerow({column: row.get(column, "") for column in PROJECT_COLUMNS})


def save_project(
    email,
    name,
    currency,
    investment,
    revenue,
    costs,
    years,
    annual,
    total,
    roi_value,
    payback_value,
    recommendation,
    projects_file=PROJECTS_FILE
):
    _upgrade_projects_file(projects_file)

    with open(projects_file, "a", encoding="utf-8", newline="") as file: # "a" = acrescentar ao fim
        writer = csv.DictWriter(file, fieldnames=PROJECT_COLUMNS)

        if file.tell() == 0:
            writer.writeheader() #se a posição atual for 0, é um cabecalho

        writer.writerow({
            "email": normalize_email(email),
            "name": name,
            "currency": currency,
            "investment": investment,
            "revenue": revenue,
            "costs": costs,
            "years": years,
            "annual_profit": annual,
            "total_profit": total,
            "roi": round(roi_value, 2),
            "payback": format_payback(payback_value) if payback_value is not None else "-",
            "recommendation": recommendation
        })


def load_projects(email, projects_file=PROJECTS_FILE):
    """Devolve só os projetos que pertencem a este email."""
    email = normalize_email(email)
    try:
        with open(projects_file, encoding="utf-8", newline="") as file:
            return [p for p in csv.DictReader(file) if p.get("email") == email]
    except FileNotFoundError:
        return []


def show_projects(email):
    projects = load_projects(email)

    if not projects:
        print("No saved projects yet.")
        return

    print()
    print("SAVED PROJECTS")
    print("------------------------------------")

    for project in projects:
        print("Project:", project["name"])
        print("Currency:", project["currency"])
        print("Initial Investment:", project["investment"])
        print("Annual Revenue:", project["revenue"])
        print("Annual Costs:", project["costs"])
        print("Duration:", project["years"], "years")
        print("Annual Profit:", project["annual_profit"])
        print("Total Profit:", project["total_profit"])
        print("ROI:", project["roi"], "%")
        print("Payback Period:", project["payback"])
        print("Recommendation:", project["recommendation"])
        print("------------------------------------")


def analyse_project(email):
    name = input("Project name: ")
    currency = input("Currency: ")

    try:
        investment = int(input("Initial Investment: "))
        revenue = int(input("Expected Annual Revenue: "))
        costs = int(input("Expected Annual Costs: "))
        years = int(input("Duration (number of years): "))
    except ValueError:
        print("Invalid input: please write whole numbers.")
        return

    if investment <= 0:
        print("Invalid project: initial investment must be greater than 0.")
        return

    if years <= 0:
        print("Invalid project: duration must be greater than 0.")
        return

    annual = annual_profit(revenue, costs)

    if annual <= 0:
        print("Invalid project: annual profit must be greater than 0.")
        return

    total = total_profit(annual, years, investment)
    roi_value = roi(total, investment)
    payback_value = payback(investment, annual)
    recommendation = roi_classification(roi_value)

    print()
    print("FINANCIAL ANALYSIS")
    print("------------------------------------")
    print("Initial Investment:", investment, currency)
    print("Annual Revenue:", revenue, currency)
    print("Annual Costs:", costs, currency)
    print("Annual Profit:", annual, currency)
    print("Total Profit:", total, currency)
    print("ROI:", round(roi_value, 2), "%")
    print("Payback Period:", format_payback(payback_value))

    print()
    print("RECOMMENDATION")
    print("------------------------------------")
    print(recommendation)

    save_project(
        email,
        name,
        currency,
        investment,
        revenue,
        costs,
        years,
        annual,
        total,
        roi_value,
        payback_value,
        recommendation
    )

    print()
    print("Project saved successfully.")


# ---------------------------------------------------------------- menus

def login_menu():
    """Pede login ou criação de conta. Devolve o email de quem entrou, ou None."""
    while True:
        print()
        print("CONSULTPY")
        print("------------------------------------")
        print("1 - Log in")
        print("2 - Create account")
        print("3 - Exit")

        option = input("Choose an option: ").strip()

        if option == "1":
            email = input("Email: ")
            password = getpass("Password: ") # a password não aparece no ecrã
            if check_login(email, password):
                print("Welcome,", normalize_email(email))
                return normalize_email(email)
            print("Wrong email or password.")

        elif option == "2":
            email = input("Email: ")
            password = getpass(f"Password (min. {MIN_PASSWORD_LENGTH} characters): ")
            confirm = getpass("Repeat password: ")
            if password != confirm:
                print("Passwords do not match.")
                continue
            error = register_user(email, password)
            if error:
                print(error)
            else:
                print("Account created. You are now logged in.")
                return normalize_email(email)

        elif option == "3":
            return None

        else:
            print("Invalid option.")


def main():
    email = login_menu()
    if email is None:
        return

    while True:
        print()
        print("CONSULTPY -", email)
        print("------------------------------------")
        print("1 - Analyse a new project")
        print("2 - View my saved projects")
        print("3 - Log out")

        option = input("Choose an option: ").strip()

        if option == "1":
            analyse_project(email)

        elif option == "2":
            show_projects(email)

        elif option == "3":
            print("Goodbye!")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
