"""Pages Streamlit de l'espace de travail (utilisateur authentifié).

La logique métier et les contrôles de droits restent dans workflow.py ;
ces pages n'agissent que pour l'utilisateur de la session.
"""
import pandas as pd
import streamlit as st

import theme
import workflow as wf
from core import NOMS_PROFIL, connexion, listes, reference, utilisateur_courant


def _login():
    return utilisateur_courant()["login"]


def _refus(e):
    st.error(str(e) + " L'opération a été consignée dans le journal.")


def _statut_badge(s):
    return {"soumis": "soumis", "valide": "validé", "rejete": "rejeté", "publie": "publié"}.get(s, s)


# ---------------------------------------------------------------- soumission
def page_soumission():
    con, login = connexion(), _login()
    u = wf.utilisateur(con, login)
    theme.bandeau("Espace de travail")
    theme.titre("Soumission des données régionales",
                "Saisie, contrôles automatiques puis envoi pour validation.", "Contributeur")
    regions, secteurs = listes()
    if u["role"] == "contributeur" and u["region"]:
        st.info(f"Vous êtes rattaché à la région **{u['region']}** : vous ne pouvez soumettre que pour cette région.")

    with st.form("form_soumission"):
        c1, c2, c3 = st.columns(3)
        annee = c1.number_input("Année", min_value=2021, max_value=2035, value=2025, step=1)
        idx = regions.index(u["region"]) if u["region"] in regions else 0
        region = c2.selectbox("Région", regions, index=idx)
        secteur = c3.selectbox("Secteur industriel", secteurs)
        valeurs = {}
        cols = st.columns(3)
        for i, (m, (lib, unite, _vmax)) in enumerate(wf.MESURES.items()):
            valeurs[m] = cols[i % 3].number_input(f"{lib} ({unite})", value=0.0, key=f"saisie_{m}")
        envoyer = st.form_submit_button("Soumettre pour validation", type="primary")

    if envoyer:
        try:
            sid, erreurs, alertes = wf.soumettre(con, login, int(annee), region, secteur, valeurs, reference())
            if erreurs:
                st.error("Soumission refusée par les contrôles automatiques :")
                for e in erreurs:
                    st.write("• " + e)
            else:
                st.success(f"Soumission n° {sid} enregistrée au statut « soumis ». Elle sera examinée par le gestionnaire.")
                for a in alertes:
                    st.warning("Alerte signalée au gestionnaire : " + a)
        except PermissionError as e:
            _refus(e)

    theme.section("Soumissions enregistrées")
    rows = [dict(r) for r in con.execute(
        "SELECT id,annee,region,secteur,version,statut,auteur,date_soumission,motif FROM soumissions "
        "ORDER BY id DESC LIMIT 50")]
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    else:
        st.caption("Aucune soumission pour l'instant.")


# ---------------------------------------------------------------- validation
def page_validation():
    con, login = connexion(), _login()
    theme.bandeau("Espace de travail")
    theme.titre("Contrôle et validation",
                "Examen des soumissions, validation ou rejet motivé, publication.", "Gestionnaire")
    try:
        en_attente = wf.lister(con, login, "soumis")
    except PermissionError as e:
        _refus(e)
        return

    theme.section(f"Soumissions en attente ({len(en_attente)})")
    if not en_attente:
        st.caption("Aucune soumission en attente.")
    for s in en_attente:
        titre = f"n° {s['id']} — {s['annee']} · {s['region']} · {s['secteur']} (version {s['version']})"
        with st.expander(titre + ("   alertes" if s["alertes"] else ""), expanded=bool(s["alertes"])):
            lignes = [{"Mesure": wf.MESURES[m][0], "Valeur": s["valeurs"][m], "Unité": wf.MESURES[m][1]}
                      for m in wf.MESURES if m in s["valeurs"]]
            st.table(pd.DataFrame(lignes).set_index("Mesure"))
            if s["alertes"]:
                for a in s["alertes"].split("; "):
                    st.warning(a)
            else:
                st.success("Aucune alerte : les contrôles automatiques sont passés.")
            motif = st.text_input("Motif (obligatoire en cas de rejet)", key=f"motif_{s['id']}")
            c1, c2 = st.columns(2)
            if c1.button("Valider", key=f"val_{s['id']}", type="primary"):
                wf.decider(con, login, s["id"], "valide", motif)
                st.rerun()
            if c2.button("Rejeter", key=f"rej_{s['id']}"):
                try:
                    wf.decider(con, login, s["id"], "rejete", motif)
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    n_valides = con.execute("SELECT COUNT(*) FROM soumissions WHERE statut='valide'").fetchone()[0]
    theme.section("Publication")
    st.write(f"{n_valides} soumission(s) validée(s) en attente de publication.")
    if st.button("Publier les données validées", disabled=(n_valides == 0), type="primary"):
        n = wf.publier(con, login)
        st.success(f"{n} soumission(s) publiée(s). Elles sont désormais visibles dans « Données publiées ».")


# ---------------------------------------------------------------- utilisateurs
def page_utilisateurs():
    con, login = connexion(), _login()
    theme.bandeau("Administration")
    theme.titre("Gestion des utilisateurs et des droits",
                "Comptes, profils, activation et réinitialisation des mots de passe.", "Administrateur")
    try:
        comptes = wf.lister_utilisateurs(con, login)
    except PermissionError as e:
        _refus(e)
        return

    theme.section("Comptes")
    df = pd.DataFrame(comptes).rename(columns={
        "login": "Identifiant", "nom": "Nom", "role": "Profil", "region": "Région",
        "actif": "Actif", "derniere_connexion": "Dernière connexion"})
    df["Profil"] = df["Profil"].map(lambda r: NOMS_PROFIL.get(r, r))
    df["Actif"] = df["Actif"].map(lambda a: "oui" if a else "non")
    st.dataframe(df, hide_index=True)

    theme.section("Droits par profil")
    libelles = {"soumettre": "Soumettre les données de sa région",
                "valider": "Valider ou rejeter une soumission",
                "publier": "Publier les données validées",
                "consulter_soumissions": "Consulter les soumissions",
                "gerer_utilisateurs": "Gérer les utilisateurs et profils",
                "consulter_journal": "Consulter le journal",
                "consulter_detail": "Consulter les données publiées en détail"}
    lignes = [(NOMS_PROFIL[r], " ; ".join(libelles[d] for d in sorted(wf.DROITS[r]))) for r in wf.ROLES]
    theme.tableau(["Profil", "Droits"], lignes)

    regions, _ = listes()
    t1, t2, t3 = st.tabs(["Créer un compte", "Modifier un compte", "Réinitialiser un mot de passe"])
    with t1:
        with st.form("form_creation", clear_on_submit=True):
            c1, c2 = st.columns(2)
            nouveau = c1.text_input("Identifiant (minuscules, chiffres, _ . -)")
            nom = c2.text_input("Nom affiché")
            role = c1.selectbox("Profil", wf.ROLES, format_func=lambda r: NOMS_PROFIL[r])
            region = c2.selectbox("Région (contributeur)", [""] + list(regions))
            mdp = st.text_input("Mot de passe temporaire (10 caractères minimum, lettres et chiffres)", type="password")
            st.caption("L'utilisateur devra le changer à sa première connexion.")
            if st.form_submit_button("Créer le compte", type="primary"):
                try:
                    wf.creer_utilisateur(con, login, nouveau.strip().lower(), nom.strip(), role, region, mdp)
                    st.success("Compte créé.")
                except (ValueError, PermissionError) as e:
                    st.error(str(e))
    with t2:
        cibles = [c["login"] for c in comptes]
        with st.form("form_modif"):
            cible = st.selectbox("Compte", cibles)
            role2 = st.selectbox("Nouveau profil", wf.ROLES, format_func=lambda r: NOMS_PROFIL[r], key="role_modif")
            region2 = st.selectbox("Région (contributeur)", [""] + list(regions), key="region_modif")
            actif = st.checkbox("Compte actif", value=True)
            if st.form_submit_button("Enregistrer", type="primary"):
                try:
                    if role2 == "contributeur" and not region2:
                        raise ValueError("Un contributeur doit être rattaché à une région.")
                    wf.changer_role(con, login, cible, role2, region2 if role2 == "contributeur" else "")
                    wf.activer(con, login, cible, actif)
                    st.success("Compte mis à jour.")
                except (ValueError, PermissionError) as e:
                    st.error(str(e))
    with t3:
        with st.form("form_reset", clear_on_submit=True):
            cible = st.selectbox("Compte", [c["login"] for c in comptes], key="reset_cible")
            mdp = st.text_input("Nouveau mot de passe temporaire", type="password", key="reset_mdp")
            if st.form_submit_button("Réinitialiser", type="primary"):
                try:
                    wf.reinitialiser_mot_de_passe(con, login, cible, mdp)
                    st.success("Mot de passe temporaire défini ; il devra être changé à la prochaine connexion.")
                except (ValueError, PermissionError) as e:
                    st.error(str(e))


# ---------------------------------------------------------------- journal
def page_journal():
    con, login = connexion(), _login()
    theme.bandeau("Administration")
    theme.titre("Journal des activités",
                "Historique réel : connexions, soumissions, validations, publications, accès refusés.", "Administrateur")
    try:
        lignes = wf.lire_journal(con, login)
    except PermissionError as e:
        _refus(e)
        return
    if not lignes:
        st.caption("Le journal est vide.")
        return
    df = pd.DataFrame(lignes).rename(columns={
        "horodatage": "Date", "utilisateur": "Utilisateur", "role": "Profil",
        "action": "Action", "objet": "Objet", "detail": "Détail"})
    c1, c2 = st.columns(2)
    choix = c1.selectbox("Filtrer par action", ["(toutes)"] + sorted(df["Action"].unique()))
    users = c2.selectbox("Filtrer par utilisateur", ["(tous)"] + sorted(df["Utilisateur"].dropna().unique()))
    if choix != "(toutes)":
        df = df[df["Action"] == choix]
    if users != "(tous)":
        df = df[df["Utilisateur"] == users]
    st.dataframe(df, hide_index=True)
    st.download_button("Exporter en CSV", df.to_csv(index=False).encode("utf-8"), "journal.csv", "text/csv")


# ---------------------------------------------------------------- diffusion
def page_publiees():
    con = connexion()
    u = utilisateur_courant()
    theme.titre("Données publiées",
                "Données validées par le gestionnaire : vue agrégée pour le public, vue détaillée pour les profils autorisés.",
                "Diffusion")
    rows = wf.donnees_publiees(con)
    if not rows:
        st.info("Aucune donnée n'a encore été publiée.")
        return
    df = pd.DataFrame(rows)
    detail = bool(u and wf.autorise(con, u["login"], "consulter_detail"))
    if detail:
        st.success("Accès détaillé : votre profil est autorisé à consulter le détail par région et par secteur.")
        theme.section("Détail par région et par secteur")
        st.dataframe(df, hide_index=True)
        st.download_button("Exporter en CSV", df.to_csv(index=False).encode("utf-8"), "donnees_publiees.csv", "text/csv")
    else:
        st.caption("Vue publique agrégée. Connectez-vous avec un profil autorisé pour le détail.")
    agg = df.groupby("region", as_index=False).agg(
        chiffre_affaires_milliards_gnf=("chiffre_affaires_milliards_gnf", "sum"),
        emploi_direct=("emploi_direct", "sum"))
    theme.section("Indicateurs agrégés par région")
    st.dataframe(agg, hide_index=True)
    st.bar_chart(agg.set_index("region")["chiffre_affaires_milliards_gnf"], color="#009460")
    st.caption("Les tableaux de bord Tableau Public restent alimentés par le jeu de données chargé dans l'entrepôt.")


# ---------------------------------------------------------------- compte
def page_compte(forcer=False):
    con, u = connexion(), utilisateur_courant()
    theme.titre("Mon compte", "Informations personnelles et sécurité.", "Compte")
    if forcer:
        st.warning("Votre mot de passe est temporaire : vous devez le changer avant de poursuivre.")
    theme.carte(u["nom"], f"Identifiant : <b>{u['login']}</b>",
                f"Profil : <b>{NOMS_PROFIL.get(u['role'], u['role'])}</b>"
                + (f" · Région : <b>{u['region']}</b>" if u["region"] else ""), icone="")
    theme.section("Changer mon mot de passe")
    with st.form("form_mdp", clear_on_submit=True):
        ancien = st.text_input("Mot de passe actuel", type="password")
        n1 = st.text_input("Nouveau mot de passe (10 caractères minimum, lettres et chiffres)", type="password")
        n2 = st.text_input("Confirmer le nouveau mot de passe", type="password")
        if st.form_submit_button("Mettre à jour", type="primary"):
            if n1 != n2:
                st.error("La confirmation ne correspond pas.")
            else:
                try:
                    wf.changer_mot_de_passe(con, u["login"], ancien, n1)
                    st.session_state["user"]["doit_changer"] = 0
                    st.success("Mot de passe mis à jour.")
                    st.rerun()
                except (ValueError, PermissionError) as e:
                    st.error(str(e))
