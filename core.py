"""Configuration, connexion à la base et données de référence (partagées par les pages)."""
import os
import pandas as pd
import streamlit as st

import workflow as wf

BASE = os.path.dirname(os.path.abspath(__file__))
REGIONS_DEFAUT = ["Conakry", "Kankan", "Labé", "Nzérékoré", "Kindia", "Boké", "Faranah", "Mamou"]
SECTEURS_DEFAUT = ["Agroalimentaire"]
NOMS_PROFIL = {
    "contributeur": "Contributeur régional",
    "gestionnaire": "Gestionnaire (ministère pilote)",
    "administrateur": "Administrateur technique",
    "decideur": "Décideur",
}
DUREE_SESSION_MIN = 30


def cfg(cle, defaut=None):
    """Lit un paramètre : variable d'environnement d'abord, puis st.secrets."""
    v = os.environ.get(cle)
    if v:
        return v
    try:
        return st.secrets.get(cle, defaut)
    except Exception:
        return defaut


def chemin_db():
    return cfg("OBSERVATOIRE_DB", os.path.join(BASE, "observatoire_workflow.db"))


@st.cache_resource
def connexion():
    """Ouvre la base, puis applique l'amorçage éventuel (administrateur initial, comptes de démonstration)."""
    chemin = chemin_db()
    dossier = os.path.dirname(chemin)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    con = wf.connecter(chemin)
    login, mdp = cfg("ADMIN_LOGIN"), cfg("ADMIN_PASSWORD")
    if login and mdp and wf.aucun_admin(con):
        try:
            wf.initialiser_admin(con, str(login).lower(), cfg("ADMIN_NOM", "Administrateur"), str(mdp))
        except (ValueError, PermissionError):
            pass
    demo = cfg("DEMO_PASSWORD")
    if demo:
        wf.semer_demo(con, str(demo))
    return con


def mode_demo():
    return bool(cfg("DEMO_PASSWORD"))


@st.cache_data
def reference():
    for chemin in (os.path.join(BASE, "Jeu_donnees_nettoye.xlsx"), "Jeu_donnees_nettoye.xlsx"):
        if os.path.exists(chemin):
            try:
                return pd.read_excel(chemin, sheet_name="donnees_nettoyees")
            except Exception:
                return None
    return None


def listes():
    ref = reference()
    if ref is None:
        return REGIONS_DEFAUT, SECTEURS_DEFAUT
    return sorted(ref["region"].unique()), sorted(ref["secteur_industriel"].unique())


def utilisateur_courant():
    return st.session_state.get("user")
