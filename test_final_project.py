from final_project import (
    annual_profit, total_profit, roi, roi_classification, payback, format_payback,
    valid_email, register_user, check_login, save_project, load_projects
)


# tmp_path é uma pasta temporária do pytest: os testes não mexem nos ficheiros reais
def test_valid_email():
    assert valid_email("ana@example.com")
    assert valid_email("  Ana@Example.com ")
    assert not valid_email("ana.example.com")
    assert not valid_email("ana@")


def test_register_and_login(tmp_path):
    users = tmp_path / "users.csv"
    assert register_user("ana@example.com", "segredo123", users) is None
    assert check_login("ana@example.com", "segredo123", users)
    assert check_login("ANA@example.com ", "segredo123", users)
    assert not check_login("ana@example.com", "errada123", users)
    assert not check_login("rui@example.com", "segredo123", users)


def test_password_not_stored_in_plain_text(tmp_path):
    users = tmp_path / "users.csv"
    register_user("ana@example.com", "segredo123", users)
    assert "segredo123" not in users.read_text(encoding="utf-8")


def test_register_rejects_bad_input(tmp_path):
    users = tmp_path / "users.csv"
    assert register_user("not-an-email", "segredo123", users) == "Email inválido."
    assert "pelo menos" in register_user("ana@example.com", "curta", users)
    register_user("ana@example.com", "segredo123", users)
    assert register_user("Ana@example.com", "outra12345", users) == "Já existe uma conta com esse email."


def test_each_user_sees_only_own_projects(tmp_path):
    projects = tmp_path / "projects.csv"
    save_project("ana@example.com", "Café", "Euros", 100000, 80000, 49000, 5,
                 31000, 55000, 55.0, 3.23, "rec", projects)
    save_project("rui@example.com", "Loja", "Euros", 50000, 30000, 10000, 3,
                 20000, 10000, 20.0, 2.5, "rec", projects)

    ana = load_projects("ana@example.com", projects)
    assert [p["name"] for p in ana] == ["Café"]
    assert ana[0]["payback"] == "3 anos e 3 meses"
    assert [p["name"] for p in load_projects("rui@example.com", projects)] == ["Loja"]
    assert load_projects("ninguem@example.com", projects) == []


def test_old_projects_file_is_upgraded(tmp_path):
    projects = tmp_path / "projects.csv"
    projects.write_text(
        "name,currency,investment,revenue,costs,years,annual_profit,total_profit,roi,payback,recommendation\n"
        "Antigo,Euros,1,1,1,1,1,1,1.0,1,rec\n",
        encoding="utf-8",
    )
    save_project("ana@example.com", "Novo", "Euros", 1, 2, 1, 1, 1, 0, 0.0, 1.0, "rec", projects)
    assert [p["name"] for p in load_projects("ana@example.com", projects)] == ["Novo"]
    assert load_projects("", projects)[0]["name"] == "Antigo"


def test_annual_profit():
    assert annual_profit(100000, 60000) == 40000
    assert annual_profit(50000, 20000) == 30000


def test_total_profit():
    assert total_profit(40000, 5, 100000) == 100000
    assert total_profit(30000, 3, 50000) == 40000


def test_roi():
    assert roi(100000, 100000) == 100
    assert roi(50000, 100000) == 50
    assert roi(25000, 100000) == 25


def test_roi_classification():
    assert roi_classification(120) == "A pergunta é, porque é que já não tinhas começado? Negócio íncrivel!"
    assert roi_classification(75) == "A ideia tem bastante potencial, dá-lhe uma oportunidade!"
    assert roi_classification(30) == "É uma ideia atrativa, se estiveres confiante avança!"
    assert roi_classification(15) ==  "Tem os seus riscos, pensa bem se vale a pena."
    assert roi_classification(5) == "Não desistas! Mas de momento não parece ser um negócio atrativo."


def test_payback():
    assert payback(100000, 25000) == 4
    assert payback(50000, 10000) == 5

def test_format_payback():
    assert format_payback(3.23) == "3 anos e 3 meses"
    assert format_payback(2.5) == "2 anos e 6 meses"
    assert format_payback(1.0) == "1 anos e 0 meses"