"""Portail ONIG — Observatoire National de l'Industrie de la Guinée.

Point d'entrée Streamlit : configuration, authentification, navigation par profil.
Lancement :  streamlit run app.py
"""
import time

import streamlit as st

st.set_page_config(page_title="ONIG | Observatoire National de l'Industrie", layout="wide", initial_sidebar_state="expanded")

import content
import theme
import workflow as wf
import workflow_ui
from core import DUREE_SESSION_MIN, NOMS_PROFIL, cfg, connexion, mode_demo, utilisateur_courant

theme.appliquer()
con = connexion()


# ---------------------------------------------------------------- session
def _expiration():
    """Déconnecte l'utilisateur après une période d'inactivité."""
    u = st.session_state.get("user")
    if not u:
        return
    now = time.time()
    if now - st.session_state.get("derniere_activite", now) > DUREE_SESSION_MIN * 60:
        wf.journaliser(con, u["login"], "LOGOUT", "", "session expirée (inactivité)")
        st.session_state.clear()
        st.session_state["message_login"] = "Votre session a expiré. Reconnectez-vous."
        return
    st.session_state["derniere_activite"] = now


def _ouvrir_session(row):
    st.session_state["user"] = {k: row[k] for k in ("login", "nom", "role", "region", "doit_changer")}
    st.session_state["derniere_activite"] = time.time()


def _deconnecter():
    u = st.session_state.get("user")
    if u:
        wf.journaliser(con, u["login"], "LOGOUT", "", "déconnexion")
    st.session_state.clear()


_expiration()


# ---------------------------------------------------------------- connexion
def page_connexion():
    st.markdown('<div class="login-wrap">', unsafe_allow_html=True)
    if wf.aucun_admin(con):
        st.markdown('<div class="login-card"><h2>Première installation</h2>'
                    "<p>Aucun administrateur n'est configuré. Créez le compte administrateur du portail.</p></div>",
                    unsafe_allow_html=True)
        with st.form("form_setup"):
            login = st.text_input("Identifiant administrateur", value="admin")
            nom = st.text_input("Nom affiché", value="Administrateur")
            m1 = st.text_input("Mot de passe (10 caractères minimum, lettres et chiffres)", type="password")
            m2 = st.text_input("Confirmer le mot de passe", type="password")
            if st.form_submit_button("Créer l'administrateur", type="primary", use_container_width=True):
                if m1 != m2:
                    st.error("La confirmation ne correspond pas.")
                else:
                    try:
                        wf.initialiser_admin(con, login.strip().lower(), nom.strip() or "Administrateur", m1)
                        st.success("Administrateur créé. Vous pouvez vous connecter.")
                        st.rerun()
                    except (ValueError, PermissionError) as e:
                        st.error(str(e))
        st.markdown("</div>", unsafe_allow_html=True)
        return

    st.markdown('<div class="login-card"><h2>Connexion</h2>'
                "<p>Espace réservé aux contributeurs, gestionnaires, décideurs et administrateurs.</p></div>",
                unsafe_allow_html=True)
    msg = st.session_state.pop("message_login", None)
    if msg:
        st.info(msg)
    with st.form("form_login"):
        login = st.text_input("Identifiant")
        mdp = st.text_input("Mot de passe", type="password")
        ok = st.form_submit_button("Se connecter", type="primary", use_container_width=True)
    if ok:
        try:
            row = wf.authentifier(con, login, mdp)
            if row:
                _ouvrir_session(row)
                st.rerun()
            else:
                st.error("Identifiant ou mot de passe incorrect.")
        except PermissionError as e:
            st.error(str(e))
    if mode_demo():
        with st.expander("Comptes de démonstration"):
            st.caption("Mode démonstration actif : mot de passe commun « " + str(cfg("DEMO_PASSWORD")) + " ».")
            theme.tableau(["Identifiant", "Profil"],
                          [(l, NOMS_PROFIL[r] + (f" ({g})" if g else "")) for l, _n, r, g in wf.UTILISATEURS_DEMO])
    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------- navigation
def _pages():
    u = utilisateur_courant()
    P = {}
    if u and u["doit_changer"]:
        return {"Compte": [("Mon compte", ":material/person:", "compte", lambda: workflow_ui.page_compte(True))]}
    P["Observatoire"] = [
        ("Accueil", ":material/home:", "accueil", content.page_accueil),
        ("Tableaux de bord", ":material/bar_chart:", "tableaux-de-bord", content.page_dashboards),
        ("Données publiées", ":material/folder_open:", "donnees-publiees", workflow_ui.page_publiees),
    ]
    P["Documentation"] = [
        ("Dictionnaire des données", ":material/menu_book:", "dictionnaire", content.page_documentation),
        ("Méthodologie", ":material/explore:", "methodologie", content.page_methodologie),
        ("Présentation", ":material/account_balance:", "presentation", content.page_presentation),
        ("À propos", ":material/info:", "a-propos", content.page_apropos),
    ]
    if not u:
        P["Accès"] = [("Connexion", ":material/lock:", "connexion", page_connexion)]
        return P
    travail = []
    role = u["role"]
    if role == "contributeur":
        travail.append(("Soumission des données", ":material/edit_note:", "soumission", workflow_ui.page_soumission))
    if role == "gestionnaire":
        travail += [("Contrôle et validation", ":material/fact_check:", "validation", workflow_ui.page_validation),
                    ("Sources et données", ":material/database:", "sources", content.page_sources),
                    ("Qualité et validation", ":material/science:", "qualite", content.page_qualite)]
    if role == "administrateur":
        travail += [("Gestion des utilisateurs", ":material/group:", "utilisateurs", workflow_ui.page_utilisateurs),
                    ("Journal des activités", ":material/history:", "journal", workflow_ui.page_journal)]
    if travail:
        P["Espace de travail"] = travail
    P["Compte"] = [("Mon compte", ":material/person:", "compte", workflow_ui.page_compte)]
    return P


def _barre_laterale():
    with st.sidebar:
        u = utilisateur_courant()
        if u:
            st.markdown(f'<div class="usercard"><div class="u-nom">{u["nom"]}</div>'
                        f'<div class="u-role">{NOMS_PROFIL.get(u["role"], u["role"])}'
                        + (f" · {u['region']}" if u["region"] else "") + "</div></div>", unsafe_allow_html=True)
            if st.button("Se déconnecter", use_container_width=True):
                _deconnecter()
                st.rerun()
        st.markdown('<div class="sidefoot">Système d\'information décisionnel<br>République de Guinée · 2021–2025</div>',
                    unsafe_allow_html=True)


pages = _pages()
if hasattr(st, "navigation") and hasattr(st, "Page"):
    nav = {sec: [st.Page(fn, title=t, icon=ic, url_path=url, default=(url == "accueil"))
                 for t, ic, url, fn in lst] for sec, lst in pages.items()}
    if "Compte" in nav and len(nav) == 1:  # changement de mot de passe obligatoire
        nav["Compte"][0] = st.Page(pages["Compte"][0][3], title="Mon compte", icon=":material/person:", url_path="compte", default=True)
    theme.logo()
    pg = st.navigation(nav)
    _barre_laterale()
    pg.run()
else:  # anciennes versions de Streamlit : navigation par liste
    plat = [(sec, t, fn) for sec, lst in pages.items() for t, _i, _u, fn in lst]
    with st.sidebar:
        choix = st.radio("Navigation", [f"{t}" for _s, t, _f in plat], label_visibility="collapsed")
    _barre_laterale()
    dict((t, f) for _s, t, f in plat)[choix]()

theme.pied()
