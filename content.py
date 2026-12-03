"""Pages publiques du portail ONIG."""
import re
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import theme
from core import reference

DASHBOARDS = {
    "Chiffre d'affaires industriel": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau1/lvolutionduchiffredaffairesparanne_?publish=yes",
    "Activité par région": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau2/larpartitionparrgionpourlannelaplusrcente2025?publish=yes",
    "Valeur ajoutée par secteur": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau3/Valeurajouteparsecteur?publish=yes",
    "Emploi industriel": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau4/volutiondelemploi?publish=yes",
    "Emploi féminin": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau5/Partdesfemmesparsecteur?publish=yes",
    "Émissions de CO2": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau6/missionsCO2parsecteur?publish=yes",
    "Conformité fiscale": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau7/Conformitfiscaleparrgion?publish=yes",
    "Coupures électriques": "https://public.tableau.com/app/profile/soriba.koma/viz/observatoire_industrie_guineetableau8/Coupureslectriquesparrgion?publish=yes",
}

DICTIONNAIRE = [
    ("nb_entreprises_actives", "Nombre d'entreprises actives", "Nombre", "Annuelle"),
    ("emploi_direct", "Emplois industriels directs", "Nombre", "Annuelle"),
    ("indice_production_industrielle", "Indice de production industrielle", "Indice (base 100)", "Annuelle"),
    ("chiffre_affaires_milliards_gnf", "Chiffre d'affaires industriel", "Milliards GNF", "Annuelle"),
    ("valeur_ajoutee_milliards_gnf", "Valeur ajoutée", "Milliards GNF", "Annuelle"),
    ("exportations_milliards_gnf", "Exportations", "Milliards GNF", "Annuelle"),
    ("investissement_milliards_gnf", "Investissement", "Milliards GNF", "Annuelle"),
    ("consommation_energie_mwh", "Consommation d'énergie", "MWh", "Annuelle"),
    ("consommation_eau_m3", "Consommation d'eau", "m³", "Annuelle"),
    ("jours_arret_production", "Jours d'arrêt de production", "Jours", "Annuelle"),
    ("coupures_electricite_heures", "Coupures d'électricité", "Heures", "Annuelle"),
    ("taux_utilisation_capacite_pct", "Taux d'utilisation de la capacité", "%", "Annuelle"),
    ("part_femmes_emploi_pct", "Part des femmes dans l'emploi", "%", "Annuelle"),
    ("accidents_travail_declares", "Accidents du travail déclarés", "Nombre", "Annuelle"),
    ("emissions_co2_tonnes", "Émissions de CO2", "Tonnes", "Annuelle"),
    ("conformite_fiscale_pct", "Taux de conformité fiscale", "%", "Annuelle"),
    ("maturite_numerique_score_100", "Score de maturité numérique", "Sur 100", "Annuelle"),
]


def _fmt(x):
    return f"{x:,.0f}".replace(",", " ")


def embed_url(share_url):
    m = re.search(r"/viz/([^/]+)/([^/?]+)", share_url)
    if not m:
        return share_url
    return f"https://public.tableau.com/views/{m.group(1)}/{m.group(2)}?:showVizHome=no&:embed=true"


# ---------------------------------------------------------------- accueil
def page_accueil():
    theme.hero("RÉPUBLIQUE DE GUINÉE · DONNÉES INDUSTRIELLES",
               "Observatoire National de l'Industrie",
               "Centraliser, analyser et diffuser les données industrielles pour éclairer la décision publique "
               "et soutenir le développement du secteur industriel guinéen.")
    ref = reference()
    if ref is not None:
        an = int(ref["annee"].max())
        d = ref[ref["annee"] == an]
        d0 = ref[ref["annee"] == an - 1]
        ca, ca0 = d["chiffre_affaires_milliards_gnf"].sum(), d0["chiffre_affaires_milliards_gnf"].sum()
        em, em0 = d["emploi_direct"].sum(), d0["emploi_direct"].sum()
        c = st.columns(4)
        with c[0]:
            theme.kpi("Chiffre d'affaires", f"{_fmt(ca)} Md", f"GNF · {an} · {(ca/ca0-1)*100:+.1f} % sur un an", "")
        with c[1]:
            theme.kpi("Emplois directs", _fmt(em), f"{an} · {(em/em0-1)*100:+.1f} % sur un an", "", "jaune")
        with c[2]:
            theme.kpi("Régions · Filières", f"{ref['region'].nunique()} · {ref['secteur_industriel'].nunique()}",
                      "Couverture du prototype", "", "rouge")
        with c[3]:
            theme.kpi("Période observée", f"{int(ref['annee'].min())}–{an}", f"{len(ref)} observations validées", "")

        theme.section("L'activité en un coup d'œil")
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Chiffre d'affaires par année** (milliards GNF)")
            st.area_chart(ref.groupby("annee")["chiffre_affaires_milliards_gnf"].sum(), color="#009460")
        with g2:
            st.markdown(f"**Chiffre d'affaires par région en {an}** (milliards GNF)")
            par_region = d.groupby("region")["chiffre_affaires_milliards_gnf"].sum().sort_values()
            try:
                st.bar_chart(par_region, color="#FCD116", horizontal=True)
            except TypeError:
                st.bar_chart(par_region, color="#FCD116")
    else:
        c = st.columns(4)
        for col, args in zip(c, [("Chiffre d'affaires", "68 825 Md", "GNF · 2025", ""),
                                 ("Régions", "08", "Régions administratives", ""),
                                 ("Filières", "06", "Secteurs représentés", ""),
                                 ("Période", "2021–2025", "Cinq années", "")]):
            with col:
                theme.kpi(*args)

    theme.section("Explorer")
    a, b, c3 = st.columns(3)
    with a:
        theme.carte("Tableaux de bord", "Huit tableaux interactifs : chiffre d'affaires, valeur ajoutée, emploi, "
                    "émissions, conformité fiscale, coupures électriques.", icone="")
    with b:
        theme.carte("Données publiées", "Indicateurs validés par le gestionnaire du ministère pilote, "
                    "diffusés en vue agrégée au public.", icone="")
    with c3:
        theme.carte("Documentation", "Dictionnaire de 17 mesures, méthodologie et règles de qualité pour comprendre "
                    "chaque indicateur.", icone="")


# ---------------------------------------------------------------- tableaux de bord
def page_dashboards():
    theme.titre("Centre d'analyse industrielle", "Huit tableaux de bord interactifs publiés sur Tableau Public.", "Analyse")
    choix = st.pills("Tableau de bord", list(DASHBOARDS), default=list(DASHBOARDS)[0]) \
        if hasattr(st, "pills") else st.selectbox("Tableau de bord", list(DASHBOARDS))
    choix = choix or list(DASHBOARDS)[0]
    lien = DASHBOARDS[choix]
    theme.section(choix)
    components.iframe(embed_url(lien), height=720, scrolling=True)
    st.link_button("Ouvrir sur Tableau Public ↗", lien, type="primary")


# ---------------------------------------------------------------- documentation
def page_documentation():
    theme.titre("Dictionnaire des données",
                "Définition des 17 mesures portées par la table de faits FAIT_PERFORMANCE_INDUSTRIELLE.", "Documentation")
    q = st.text_input("Rechercher un indicateur", placeholder="ex. emploi, CO2, fiscale…")
    lignes = [l for l in DICTIONNAIRE if not q or q.lower() in " ".join(l).lower()]
    theme.tableau(["Variable", "Description", "Unité", "Périodicité"], lignes)
    if not lignes:
        st.caption("Aucun indicateur ne correspond.")


# ---------------------------------------------------------------- présentation
def page_presentation():
    theme.titre("Présentation de l'Observatoire", "Mission, objectifs et publics visés.", "À propos")
    a, b = st.columns(2)
    with a:
        theme.carte("Qu'est-ce que l'ONIG ?",
                    "L'Observatoire National de l'Industrie de la Guinée est un dispositif d'information et d'aide à la "
                    "décision consacré au suivi du secteur industriel.",
                    "Il facilite la collecte, la centralisation, le traitement, l'analyse et la diffusion des données "
                    "industrielles.", icone="")
        theme.carte("Utilisateurs cibles",
                    "Administrations publiques, structures statistiques, entreprises industrielles, investisseurs, "
                    "chercheurs et partenaires au développement.", icone="")
    with b:
        theme.carte("Objectifs",
                    "• Centraliser les informations industrielles.<br>• Améliorer la disponibilité des indicateurs."
                    "<br>• Faciliter le suivi des performances sectorielles.<br>• Produire des tableaux de bord d'aide "
                    "à la décision.<br>• Diffuser l'information industrielle.", icone="")


# ---------------------------------------------------------------- méthodologie
def page_methodologie():
    theme.titre("Données et méthodologie", "Dispositif utilisé pour construire le prototype.", "Documentation")
    items = [
        ("1. Sources des données", "", "Le prototype repose sur un jeu de données synthétique élaboré à des fins de "
         "démonstration. Voir « Sources et données »."),
        ("2. Préparation et traitement", "", "Les données sont collectées, contrôlées, nettoyées et structurées avant "
         "exploitation. Les règles sont documentées et traçables — voir « Qualité et validation »."),
        ("3. Architecture décisionnelle", "", "Intégration des données, stockage dans un entrepôt MySQL, puis "
         "exploitation par des tableaux de bord et ce portail."),
        ("4. Sécurité et gouvernance", "", "Comptes nominatifs, mots de passe hachés (PBKDF2), droits par profil "
         "vérifiés côté serveur, verrouillage après échecs répétés et journal des opérations."),
        ("5. Limites du prototype", "", "Les données ne remplacent pas les données administratives ou statistiques "
         "officielles."),
    ]
    c = st.columns(2)
    for i, (t, ic, p) in enumerate(items):
        with c[i % 2]:
            theme.carte(t, p, icone=ic)


# ---------------------------------------------------------------- sources / qualité (espace de travail)
def page_sources():
    theme.bandeau("Espace de travail")
    theme.titre("Catalogue des sources de données", "Traçabilité des jeux de données alimentant l'entrepôt.", "Gestionnaire")
    theme.tableau(["Source", "Type", "Période", "Dernière mise à jour", "Statut"],
                  [("Jeu de données synthétique — Observatoire industrie Guinée", "Fichier Excel (.xlsx)", "2021 – 2025",
                    "Chargement initial de l'entrepôt", '<span class="badge">Validé</span>')])
    st.write("")
    theme.carte("Note", "Une seule source alimente l'entrepôt à ce stade. Le catalogue peut accueillir sans changement "
                "de structure les sources réelles (recensement industriel, atlas industriel, Guichet unique).")


def page_qualite():
    theme.bandeau("Espace de travail")
    theme.titre("Qualité et validation des données", "État du contrôle qualité du jeu de données.", "Gestionnaire")
    ref = reference()
    n = len(ref) if ref is not None else 240
    corr = int(ref["nb_champs_corriges"].sum()) if ref is not None and "nb_champs_corriges" in ref else 713
    c = st.columns(4)
    with c[0]:
        theme.kpi("Données reçues", str(n), "Lignes (année × région × secteur)", "", "jaune")
    with c[1]:
        theme.kpi("En vérification", "0", "Lignes", "", "jaune")
    with c[2]:
        theme.kpi("Validées", str(n), "100 % du jeu de données", "")
    with c[3]:
        theme.kpi("Anomalies corrigées", str(corr), "Imputation par la médiane du secteur", "", "rouge")
    st.write("")
    theme.carte("Règles de qualité appliquées",
                "<b>Contrôle de typage</b> — détection des valeurs incohérentes avec le type attendu à l'entrée de l'ETL.",
                "<b>Imputation documentée</b> — valeurs manquantes ou aberrantes remplacées par la médiane du secteur.",
                "<b>Traçabilité</b> — chaque correction est consignée dans un journal de qualité.", icone="")


def page_apropos():
    theme.titre("À propos du projet", "Un prototype académique.", "À propos")
    a, b = st.columns(2)
    with a:
        theme.carte("Observatoire National de l'Industrie de la Guinée",
                    "Prototype réalisé dans le cadre d'un mémoire de Master 2 en Statistique et Informatique "
                    "Décisionnelle (SID), Université Alioune Diop de Bambey.",
                    "Il illustre la conception d'une plateforme de valorisation des données industrielles à travers un "
                    "système d'information décisionnel.", icone="")
    with b:
        theme.carte("Technologies", "Python · Streamlit · SQLite (flux de travail) · MySQL (entrepôt) · Tableau Public",
                    "<b>Conception :</b> Soriba Koma<br><b>Formation :</b> Master 2 SID", icone="")
