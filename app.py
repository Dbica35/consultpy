import streamlit as st
from final_project import (
    annual_profit,
    total_profit,
    roi,
    payback,
    format_payback,
    roi_classification,
    register_user,
    check_login,
    normalize_email,
    save_project,
    load_projects,
    MIN_PASSWORD_LENGTH
)

#dar nome ao site
st.set_page_config(page_title="Projeto_Diogo", page_icon="📊")

st.title("Análise financeira de projetos")

# st.session_state guarda quem está ligado enquanto o separador estiver aberto
if "user" not in st.session_state:
    st.session_state.user = None


def login_page():
    st.write("Entra na tua conta para analisar projetos e ver os teus relatórios anteriores.")

    tab_login, tab_register = st.tabs(["Entrar", "Criar conta"])

    with tab_login:
        with st.form("login"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Entrar"):
                if check_login(email, password):
                    st.session_state.user = normalize_email(email)
                    st.rerun()
                else:
                    st.error("Email ou password errados.")

    with tab_register:
        with st.form("register"):
            email = st.text_input("Email")
            password = st.text_input(
                f"Password (mínimo {MIN_PASSWORD_LENGTH} caracteres)", type="password"
            )
            confirm = st.text_input("Repetir password", type="password")
            if st.form_submit_button("Criar conta"):
                if password != confirm:
                    st.error("As passwords não coincidem.")
                else:
                    error = register_user(email, password)
                    if error:
                        st.error(error)
                    else:
                        st.session_state.user = normalize_email(email)
                        st.rerun()


def new_project(user):
    st.write("Preenche os dados para calcular o lucro anual.")

    name = st.text_input("Nome do projeto")

    revenue = st.number_input(
        "Receita anual (€)",
        min_value=0.0,
        value=75000.00,
        step=100.0
    )

    costs = st.number_input(
        "Custos anuais (€)",
        min_value=0.0,
        value=25000.00,
        step=100.0
    )

    investment = st.number_input(
        "Investimento inicial (€)",
        min_value=1.0,
        value=100000.0,
        step=1000.0
    )

    years = st.number_input(
        "Duração do projeto (anos)",
        min_value=1,
        value=5,
        step=1
    )

    if st.button("Calcular e guardar"):
        if not name.strip():
            st.warning("Introduz o nome do projeto.")
            return

        annual = annual_profit(revenue, costs)
        total = total_profit(annual, years, investment)
        roi_value = roi(total, investment)

        st.subheader(f"Resultados: {name}")
        st.metric("Lucro anual", f"{annual:.2f} €")
        st.metric("Lucro total após investimento", f"{total:.2f} €")
        st.metric("ROI no período escolhido", f"{roi_value:.2f}%")
        recommendation = roi_classification(roi_value)

        st.divider()
        st.subheader("Recomendação com base no ROI")

        if roi_value >= 25:
            st.success(f"**{recommendation}**") #sucess = cor verde
        elif roi_value >= 10:
            st.warning(f"**{recommendation}**") #warning = cor amarela
        else:
            st.error(f"**{recommendation}**") #error = cor vermelha

        payback_value = None
        if annual > 0:
            st.success("As receitas anuais são superiores aos custos.")
            payback_value = payback(investment, annual)

            st.write(
                "Tempo de recuperação do investimento:",
                format_payback(payback_value)
            )
        elif annual == 0:
            st.warning("As receitas anuais são iguais aos custos.")
        else:
            st.error("Os custos anuais são superiores às receitas.")

        save_project(
            user,
            name.strip(),
            "Euros",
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
        st.info("Projeto guardado nos teus relatórios.")


def my_reports(user):
    projects = load_projects(user)

    if not projects:
        st.write("Ainda não tens projetos guardados.")
        return

    st.write(f"Tens {len(projects)} projeto(s) guardado(s).")

    # o mais recente aparece primeiro
    for project in reversed(projects):
        with st.expander(f"{project['name']} — ROI {project['roi']}%"):
            st.write("Moeda:", project["currency"])
            st.write("Investimento inicial:", project["investment"])
            st.write("Receita anual:", project["revenue"])
            st.write("Custos anuais:", project["costs"])
            st.write("Duração:", project["years"], "anos")
            st.write("Lucro anual:", project["annual_profit"])
            st.write("Lucro total:", project["total_profit"])
            st.write("ROI:", project["roi"], "%")
            st.write("Tempo de recuperação:", project["payback"])
            st.write("Recomendação:", project["recommendation"])


if st.session_state.user is None:
    login_page()
else:
    user = st.session_state.user

    col_user, col_logout = st.columns([4, 1])
    col_user.caption(f"Sessão iniciada como **{user}**")
    if col_logout.button("Sair"):
        st.session_state.user = None
        st.rerun()

    tab_new, tab_reports = st.tabs(["Novo projeto", "Os meus relatórios"])
    with tab_new:
        new_project(user)
    with tab_reports:
        my_reports(user)
