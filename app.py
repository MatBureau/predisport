import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from datetime import datetime
from api_nhl import api
from database import PredictionTracker

st.set_page_config(
    page_title="PrediSport - NHL Stats",
    page_icon="🏒",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "PrediSport NHL - Statistiques en temps réel"
    }
)

st.markdown("""
    <style>
    /* Imports de polices modernes */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    /* Variables CSS */
    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --success-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --dark-gradient: linear-gradient(135deg, #434343 0%, #000000 100%);
        --neon-blue: #00f2ff;
        --neon-purple: #bf00ff;
        --card-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
        --hover-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
    }

    /* Animations */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes pulse {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.05);
        }
    }

    @keyframes shimmer {
        0% {
            background-position: -1000px 0;
        }
        100% {
            background-position: 1000px 0;
        }
    }

    @keyframes glow {
        0%, 100% {
            box-shadow: 0 0 5px var(--neon-blue), 0 0 10px var(--neon-blue);
        }
        50% {
            box-shadow: 0 0 20px var(--neon-blue), 0 0 30px var(--neon-blue);
        }
    }

    /* Style général */
    .main {
        padding-top: 0rem;
        font-family: 'Poppins', sans-serif;
        animation: fadeInUp 0.6s ease-out;
    }

    /* Cacher l'en-tête Streamlit */
    header[data-testid="stHeader"] {
        display: none;
    }

    /* Réduire l'espace en haut */
    .block-container {
        padding-top: 1rem;
    }

    /* Titres */
    h1 {
        color: #667eea;
        padding-bottom: 1rem;
        font-weight: 700;
        animation: fadeInUp 0.8s ease-out;
    }

    h2 {
        color: #667eea;
        padding-top: 1rem;
        padding-bottom: 0.5rem;
        font-weight: 600;
    }

    h3 {
        color: #764ba2;
        padding-bottom: 0.5rem;
        font-weight: 600;
    }

    /* Tabs modernes */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background: linear-gradient(90deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        padding: 10px;
        border-radius: 15px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
        font-size: 16px;
        font-weight: 600;
        border-radius: 10px;
        transition: all 0.3s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(102, 126, 234, 0.2);
        transform: translateY(-2px);
    }

    /* Carte de match moderne */
    .match-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        border: 2px solid rgba(102, 126, 234, 0.3);
        box-shadow: var(--card-shadow);
        transition: all 0.3s ease;
        animation: fadeInUp 0.5s ease-out;
    }

    .match-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 24px rgba(102, 126, 234, 0.4);
        border-color: rgba(102, 126, 234, 0.6);
    }

    /* Boîte de statistiques moderne avec gradient animé */
    .stat-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 10px;
        box-shadow: var(--card-shadow);
        transition: all 0.3s ease;
        animation: fadeInUp 0.5s ease-out;
        position: relative;
        overflow: hidden;
    }

    .stat-box::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(
            45deg,
            transparent,
            rgba(255, 255, 255, 0.1),
            transparent
        );
        transform: rotate(45deg);
        animation: shimmer 3s infinite;
    }

    .stat-box:hover {
        transform: translateY(-5px) scale(1.02);
        box-shadow: var(--hover-shadow);
        animation: pulse 1s infinite;
    }

    /* Carte de joueur ultra-moderne */
    .player-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 2px solid rgba(102, 126, 234, 0.3);
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: var(--card-shadow);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        animation: fadeInUp 0.5s ease-out;
        position: relative;
        overflow: hidden;
    }

    .player-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.1), transparent);
        transition: left 0.5s ease;
    }

    .player-card:hover::before {
        left: 100%;
    }

    .player-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 15px 30px rgba(102, 126, 234, 0.3);
        border-color: rgba(102, 126, 234, 0.5);
    }

    /* Podium moderne */
    .podium-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 3px solid;
        border-radius: 20px;
        padding: 25px;
        margin-bottom: 20px;
        box-shadow: var(--card-shadow);
        transition: all 0.3s ease;
        animation: fadeInUp 0.6s ease-out;
    }

    .podium-card.gold {
        border-color: #FFD700;
        background: linear-gradient(135deg, #2a2416 0%, #1a1a2e 100%);
        box-shadow: 0 8px 16px rgba(255, 215, 0, 0.3);
    }

    .podium-card.silver {
        border-color: #C0C0C0;
        background: linear-gradient(135deg, #252525 0%, #1a1a2e 100%);
        box-shadow: 0 8px 16px rgba(192, 192, 192, 0.3);
    }

    .podium-card.bronze {
        border-color: #CD7F32;
        background: linear-gradient(135deg, #261f1a 0%, #1a1a2e 100%);
        box-shadow: 0 8px 16px rgba(205, 127, 50, 0.3);
    }

    .podium-card:hover {
        transform: scale(1.05) translateY(-10px);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
    }

    /* Tooltip moderne */
    .tooltip-container {
        position: relative;
        display: inline-block;
        cursor: help;
        color: inherit;
        font-weight: inherit;
        transition: all 0.3s ease;
    }

    .tooltip-container:hover {
        opacity: 0.8;
        transform: translateY(-2px);
    }

    .tooltip-container .tooltip-text {
        visibility: hidden;
        width: 250px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #fff;
        text-align: center;
        border-radius: 10px;
        padding: 12px;
        position: absolute;
        z-index: 1000;
        bottom: 125%;
        left: 50%;
        margin-left: -125px;
        opacity: 0;
        transition: opacity 0.3s, transform 0.3s;
        transform: translateY(10px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
        font-size: 14px;
        font-weight: 400;
        pointer-events: none;
    }

    .tooltip-container .tooltip-text::after {
        content: "";
        position: absolute;
        top: 100%;
        left: 50%;
        margin-left: -8px;
        border-width: 8px;
        border-style: solid;
        border-color: #764ba2 transparent transparent transparent;
    }

    .tooltip-container:hover .tooltip-text {
        visibility: visible;
        opacity: 1;
        transform: translateY(0);
    }

    /* Boutons modernes */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }

    .stButton > button:active {
        transform: translateY(0);
    }

    /* DataFrames modernes */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: var(--card-shadow);
    }

    /* Sidebar moderne */
    .css-1d391kg {
        background: linear-gradient(180deg, #1e1e2e 0%, #2a2a3e 100%);
    }

    /* Mode sombre général */
    .stApp {
        background-color: #0e0e1a;
        color: #e0e0e0;
    }

    /* Cacher les boutons de lien à côté des headers */
    .css-1kyxreq {
        display: none;
    }

    button[kind="header"] {
        display: none !important;
    }

    /* Cacher tous les boutons de copie/lien dans les headers */
    h1 button, h2 button, h3 button, h4 button {
        display: none !important;
    }

    /* Metrics modernes */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Badge de position */
    .position-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 12px;
        margin: 0 5px;
        transition: all 0.3s ease;
    }

    .position-badge.C {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }

    .position-badge.L, .position-badge.R {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
    }

    .position-badge.D {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
    }

    .position-badge:hover {
        transform: scale(1.1);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
    }

    /* Scrollbar personnalisée */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }

    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    </style>
    """, unsafe_allow_html=True)

def tooltip(text, tooltip_text):
    return f'''<span class="tooltip-container">{text}<span class="tooltip-text">{tooltip_text}</span></span>'''

def position_badge(position):
    tooltips_positions = {
        'C': 'Centre - Joueur au centre de la glace',
        'L': 'Left Wing - Ailier gauche',
        'R': 'Right Wing - Ailier droit',
        'D': 'Défenseur - Joue en défense'
    }
    return f'''<span class="tooltip-container position-badge {position}">{position}<span class="tooltip-text">{tooltips_positions.get(position, position)}</span></span>'''

def get_stat_tooltip(stat):
    tooltips = {
        'MJ': 'Matchs Joués - Nombre total de matchs disputés',
        'V': 'Victoires - Nombre de matchs gagnés',
        'D': 'Défaites - Nombre de matchs perdus en temps réglementaire',
        'DP': 'Défaites en Prolongation - Matchs perdus après le temps réglementaire (1 point obtenu)',
        'PTS': 'Points - Total de points au classement (V=2pts, DP=1pt)',
        '% Victoires': 'Pourcentage de victoires - Ratio de réussite de l\'équipe',
        'Diff buts': 'Différentiel de buts - Différence entre buts marqués et encaissés',
        'BP': 'Buts Pour - Nombre de buts marqués par l\'équipe',
        'BC': 'Buts Contre - Nombre de buts encaissés par l\'équipe',
        'Buts': 'Buts marqués - Nombre de fois que le joueur a marqué',
        'Passes': 'Passes décisives - Nombre d\'assists sur des buts',
        'Points': 'Points totaux - Somme des buts et des passes (Buts + Passes)',
        '+/-': 'Plus/Moins - Différence entre buts pour/contre quand le joueur est sur la glace',
        'Tirs': 'Tirs au but - Nombre total de tirs effectués',
        '% Tir': 'Pourcentage de tirs - Ratio buts marqués / tirs effectués',
        'Temps/Match': 'Temps de jeu moyen - Temps passé sur la glace par match'
    }
    return tooltips.get(stat, stat)

st.title("🏒 PrediSport - Statistiques NHL")

with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 20px;">
        <h1 style="color: #667eea; margin: 0;">🏒 NHL</h1>
        <p style="color: #999; margin: 5px 0;">PrediSport</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white; padding: 15px; border-radius: 10px; margin-bottom: 15px; text-align: center;">
        <strong>📊 Navigation</strong>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏠 Accueil", "👥 Équipes", "⭐ Stats Joueurs", "🥅 Gardiens", "📊 Graphiques", "⚖️ Comparaison", "💰 Analyses Pro", "📈 Performance"],
        label_visibility="collapsed"
    )
    st.markdown("---")

    if st.button("🔄 Actualiser les données", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("---")

    with st.expander("💡 Aide & Astuces"):
        st.markdown("""
        **Comment utiliser l'application:**

        - **Survolez** les termes soulignés pour voir leur explication
        - Les **positions** sont colorées:
          - 🟣 Centre (C)
          - 🔴 Ailiers (L/R)
          - 🔵 Défenseurs (D)
        - Cliquez sur **Actualiser** pour mettre à jour les données
        """)

    st.markdown("---")
    st.caption(f"🕒 Dernière mise à jour: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    st.caption("📡 Source: API NHL Officielle")

if page == "🏠 Accueil":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            ⚡ Tableau de bord NHL en temps réel
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Suivez les statistiques, classements et matchs de la NHL
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="stat-box">
            <div style="font-size: 3rem; margin-bottom: 10px;">🏒</div>
            <h3 style="color: white; margin: 0; font-size: 2.5rem;">32</h3>
            <p style="margin: 5px 0 0 0; font-size: 1.1rem; opacity: 0.9;">Équipes NHL</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="stat-box" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <div style="font-size: 3rem; margin-bottom: 10px;">🏆</div>
            <h3 style="color: white; margin: 0; font-size: 2rem;">Saison</h3>
            <p style="margin: 5px 0 0 0; font-size: 1.1rem; opacity: 0.9;">2025-2026</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="stat-box" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            <div style="font-size: 3rem; margin-bottom: 10px;">📡</div>
            <h3 style="color: white; margin: 0; font-size: 2rem;">En direct</h3>
            <p style="margin: 5px 0 0 0; font-size: 1.1rem; opacity: 0.9;">Données temps réel</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                padding: 15px; border-radius: 15px; margin-bottom: 20px; text-align: center;">
        <strong style="font-size: 1.1rem; color: #e0e0e0;">🔗 Navigation rapide:</strong>
        <a href="#classement" style="margin: 0 15px; color: #89a0ff; text-decoration: none; font-weight: 600;">🏆 Classement</a> |
        <a href="#matchs" style="margin: 0 15px; color: #89a0ff; text-decoration: none; font-weight: 600;">📅 Matchs</a>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div id="classement"></div>', unsafe_allow_html=True)
    st.subheader("🏆 Classement NHL")

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                padding: 15px; border-radius: 10px; margin-bottom: 15px; text-align: center;">
        <strong style="color: #e0e0e0;">Légende:</strong>
        <span style="color: #e0e0e0;">
            {tooltip('MJ', get_stat_tooltip('MJ'))} •
            {tooltip('V', get_stat_tooltip('V'))} •
            {tooltip('D', get_stat_tooltip('D'))} •
            {tooltip('DP', get_stat_tooltip('DP'))} •
            {tooltip('PTS', get_stat_tooltip('PTS'))} •
            {tooltip('% Victoires', get_stat_tooltip('% Victoires'))}
        </span>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("Chargement du classement..."):
        standings_df = api.get_standings_dataframe()

        if not standings_df.empty:
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### 🔵 Conférence Est - Top 8")
                est_df = standings_df[standings_df['Conférence'] == 'Est'].head(8)
                st.dataframe(
                    est_df[['Équipe', 'MJ', 'V', 'D', 'DP', 'PTS', '% Victoires']],
                    hide_index=True,
                    use_container_width=True
                )

            with col2:
                st.markdown("#### 🔴 Conférence Ouest - Top 8")
                ouest_df = standings_df[standings_df['Conférence'] == 'Ouest'].head(8)
                st.dataframe(
                    ouest_df[['Équipe', 'MJ', 'V', 'D', 'DP', 'PTS', '% Victoires']],
                    hide_index=True,
                    use_container_width=True
                )
        else:
            st.error("Impossible de charger le classement")

    st.markdown("---")

    st.markdown('<div id="matchs"></div>', unsafe_allow_html=True)
    st.subheader("📅 Prochains matchs")

    with st.spinner("Chargement des matchs..."):
        games = api.get_upcoming_games(days=7)

        if games:
            games_by_date = {}
            for game in games:
                date = game['date']
                if date not in games_by_date:
                    games_by_date[date] = []
                games_by_date[date].append(game)

            for date, day_games in games_by_date.items():
                st.markdown(f"### {date} - {day_games[0]['day']}")

                for game in day_games:
                    is_final = game['game_state'] in ['FINAL', 'OFF']

                    col1, col2, col3 = st.columns([2, 1, 2])

                    with col1:
                        st.markdown(f"""
                        <div style="text-align: right; padding: 10px;">
                            <img src="{game['away_logo']}" width="60" style="vertical-align: middle;">
                            <span style="font-size: 1.3rem; font-weight: bold; color: #e0e0e0; margin-left: 10px;">
                                {game['away_team']}
                            </span>
                        </div>
                        """, unsafe_allow_html=True)

                    with col2:
                        if is_final and game.get('away_score') is not None:
                            winner_away = game['away_score'] > game['home_score']
                            winner_home = game['home_score'] > game['away_score']
                            st.markdown(f"""
                            <div style="text-align: center; padding: 10px;">
                                <div style="font-size: 2rem; font-weight: bold; color: {'#4facfe' if winner_away else '#999'};">
                                    {game['away_score']}
                                </div>
                                <div style="font-size: 1rem; color: #999; margin: 5px 0;">
                                    FINAL{' ' + game['period'] if game.get('period') and game['period'] != 'REG' else ''}
                                </div>
                                <div style="font-size: 2rem; font-weight: bold; color: {'#4facfe' if winner_home else '#999'};">
                                    {game['home_score']}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div style="text-align: center; padding: 10px;">
                                <div style="font-size: 1.5rem; font-weight: bold; color: #667eea;">VS</div>
                                <div style="font-size: 0.9rem; color: #999; margin-top: 5px;">
                                    {game['start_time'][:10] if game.get('start_time') else 'À venir'}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                    with col3:
                        st.markdown(f"""
                        <div style="text-align: left; padding: 10px;">
                            <span style="font-size: 1.3rem; font-weight: bold; color: #e0e0e0; margin-right: 10px;">
                                {game['home_team']}
                            </span>
                            <img src="{game['home_logo']}" width="60" style="vertical-align: middle;">
                        </div>
                        """, unsafe_allow_html=True)

                    # Informations supplémentaires et actions
                    st.markdown(f"""
                    <div style="text-align: center; color: #999; font-size: 0.9rem; margin-bottom: 10px;">
                        📍 {game['venue']}
                    </div>
                    """, unsafe_allow_html=True)

                    if is_final:
                        col_gc, col_recap, col_cond = st.columns(3)

                        with col_gc:
                            if game.get('gamecenter_link'):
                                st.link_button(
                                    "📊 GameCenter",
                                    f"https://www.nhl.com{game['gamecenter_link']}",
                                    use_container_width=True
                                )

                        with col_recap:
                            if game.get('recap_video'):
                                if st.button(f"🎬 Highlights", key=f"recap_{game['game_id']}", use_container_width=True):
                                    st.session_state[f'show_recap_{game["game_id"]}'] = not st.session_state.get(f'show_recap_{game["game_id"]}', False)

                        with col_cond:
                            if game.get('condensed_game'):
                                if st.button(f"⏱️ Condensé", key=f"cond_{game['game_id']}", use_container_width=True):
                                    st.session_state[f'show_cond_{game["game_id"]}'] = not st.session_state.get(f'show_cond_{game["game_id"]}', False)

                        if st.session_state.get(f'show_recap_{game["game_id"]}', False) and game.get('recap_video'):
                            st.markdown("#### 🎬 Highlights (3 min)")
                            st.info("⏳ La vidéo commence après une courte publicité NHL (environ 15 secondes)")
                            components.iframe(
                                f"https://www.nhl.com{game['recap_video']}",
                                height=500,
                                scrolling=False
                            )

                        if st.session_state.get(f'show_cond_{game["game_id"]}', False) and game.get('condensed_game'):
                            st.markdown("#### ⏱️ Match condensé")
                            st.info("⏳ La vidéo commence après une courte publicité NHL (environ 15 secondes)")
                            components.iframe(
                                f"https://www.nhl.com{game['condensed_game']}",
                                height=500,
                                scrolling=False
                            )

                    else:
                        prediction = api.predict_match_outcome(game['home_abbrev'], game['away_abbrev'], game['date'])

                        if prediction:
                            # Sauvegarder la prédiction dans la base de données
                            tracker = PredictionTracker()
                            game_id = str(game['game_id'])
                            if not tracker.prediction_exists(game_id):
                                tracker.save_prediction(
                                    game_id=game_id,
                                    date=game['date'],
                                    home_team=game['home_abbrev'],
                                    away_team=game['away_abbrev'],
                                    prediction=prediction
                                )
                            winner = prediction['recommendation']
                            confidence_color = "#4facfe" if prediction['confidence'] in ['Très élevée', 'Élevée'] else "#FFA500" if prediction['confidence'] == 'Moyenne' else "#999"

                            # Extraire toutes les valeurs
                            winner_prob = prediction['home_win_prob'] if winner == prediction['home_team'] else prediction['away_win_prob']
                            over_under = "Over 5.5" if prediction['over_5_5_prob'] > prediction['under_5_5_prob'] else "Under 5.5"
                            ou_prob = max(prediction['over_5_5_prob'], prediction['under_5_5_prob'])
                            score_home = round(prediction['expected_goals_home'])
                            score_away = round(prediction['expected_goals_away'])
                            total_xg = prediction['total_expected_goals']
                            confidence = prediction['confidence']
                            ot_prob = prediction['ot_prob']

                            # Construire le HTML complètement
                            html_content = '<div style="background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 165, 0, 0.2) 100%); padding: 20px; border-radius: 15px; margin: 15px 0;">'
                            html_content += '<h4 style="color: #FFD700; margin: 0 0 15px 0;">💰 Paris recommandés</h4>'
                            html_content += '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px;">'

                            # Card 1 - Vainqueur
                            html_content += '<div style="background: rgba(102, 126, 234, 0.3); padding: 15px; border-radius: 10px; text-align: center;">'
                            html_content += '<p style="color: #999; margin: 0; font-size: 0.85rem;">🏆 Vainqueur</p>'
                            html_content += f'<p style="color: #4facfe; font-size: 1.3rem; font-weight: bold; margin: 10px 0;">{winner}</p>'
                            html_content += f'<p style="color: #ccc; margin: 0; font-size: 0.9rem;">{winner_prob}% de chances</p>'
                            html_content += '</div>'

                            # Card 2 - Total buts
                            html_content += '<div style="background: rgba(245, 87, 108, 0.3); padding: 15px; border-radius: 10px; text-align: center;">'
                            html_content += '<p style="color: #999; margin: 0; font-size: 0.85rem;">🎲 Total buts</p>'
                            html_content += f'<p style="color: #f5576c; font-size: 1.3rem; font-weight: bold; margin: 10px 0;">{over_under}</p>'
                            html_content += f'<p style="color: #ccc; margin: 0; font-size: 0.9rem;">{ou_prob}% de chances</p>'
                            html_content += '</div>'

                            # Card 3 - Score prédit
                            html_content += '<div style="background: rgba(79, 172, 254, 0.3); padding: 15px; border-radius: 10px; text-align: center;">'
                            html_content += '<p style="color: #999; margin: 0; font-size: 0.85rem;">⚡ Score prédit</p>'
                            html_content += f'<p style="color: #00f2fe; font-size: 1.3rem; font-weight: bold; margin: 10px 0;">{score_home} - {score_away}</p>'
                            html_content += f'<p style="color: #ccc; margin: 0; font-size: 0.9rem;">xG: {total_xg}</p>'
                            html_content += '</div>'

                            html_content += '</div>'

                            # Confiance
                            html_content += '<div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; margin-top: 15px; text-align: center;">'
                            html_content += '<p style="color: #ccc; margin: 0; font-size: 0.95rem;">'
                            html_content += f'💪 Confiance : <strong style="color: {confidence_color};">{confidence}</strong>'
                            if ot_prob > 10:
                                html_content += f'<span style="margin-left: 15px;">|</span> ⏱️ Prolongation : <strong>{ot_prob}%</strong>'
                            html_content += '</p></div></div>'

                            st.markdown(html_content, unsafe_allow_html=True)

                            with st.expander("📊 Voir l'analyse détaillée"):
                                col_a, col_b = st.columns(2)

                                with col_a:
                                    st.markdown(f"**🏠 {prediction['home_team']}**")
                                    st.markdown(f"- Victoire : {prediction['home_win_prob']}%")
                                    st.markdown(f"- Victoire en régulier : {prediction['home_reg_prob']}%")
                                    st.markdown(f"- Buts attendus : {prediction['expected_goals_home']}")

                                    if prediction.get('home_advanced'):
                                        st.markdown("**📈 Stats avancées**")
                                        adv = prediction['home_advanced']
                                        st.markdown(f"- Power Play : {adv.get('pp_pct', 0)}%")
                                        st.markdown(f"- Penalty Kill : {adv.get('pk_pct', 0)}%")
                                        st.markdown(f"- Faceoffs : {adv.get('faceoff_pct', 0)}%")
                                        st.markdown(f"- % Tirs : {adv.get('shooting_pct', 0)}%")

                                    if prediction.get('home_fatigue'):
                                        fat = prediction['home_fatigue']
                                        if fat['is_back_to_back']:
                                            st.warning("⚠️ Back-to-back (-10% xG)")
                                        if fat['travel_fatigue'] > 0:
                                            st.warning(f"✈️ Fatigue voyage: {fat['travel_fatigue']}/6")

                                with col_b:
                                    st.markdown(f"**✈️ {prediction['away_team']}**")
                                    st.markdown(f"- Victoire : {prediction['away_win_prob']}%")
                                    st.markdown(f"- Victoire en régulier : {prediction['away_reg_prob']}%")
                                    st.markdown(f"- Buts attendus : {prediction['expected_goals_away']}")

                                    if prediction.get('away_advanced'):
                                        st.markdown("**📈 Stats avancées**")
                                        adv = prediction['away_advanced']
                                        st.markdown(f"- Power Play : {adv.get('pp_pct', 0)}%")
                                        st.markdown(f"- Penalty Kill : {adv.get('pk_pct', 0)}%")
                                        st.markdown(f"- Faceoffs : {adv.get('faceoff_pct', 0)}%")
                                        st.markdown(f"- % Tirs : {adv.get('shooting_pct', 0)}%")

                                    if prediction.get('away_fatigue'):
                                        fat = prediction['away_fatigue']
                                        if fat['is_back_to_back']:
                                            st.warning("⚠️ Back-to-back (-10% xG)")
                                        if fat['travel_fatigue'] > 0:
                                            st.warning(f"✈️ Fatigue voyage: {fat['travel_fatigue']}/6")

                                st.info("📌 Modèle avancé intégrant : forme récente (60%), saison (40%), stats avancées (PP%, PK%, Faceoff%, tirs), back-to-back, fatigue voyage, et avantage domicile.")

                        if game.get('gamecenter_link'):
                            st.link_button(
                                "📊 Aperçu du match",
                                f"https://www.nhl.com{game['gamecenter_link']}",
                                use_container_width=True
                            )

                    st.markdown("---")
        else:
            st.warning("Aucun match à venir trouvé")

elif page == "👥 Équipes":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(240, 147, 251, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            👥 Statistiques des équipes NHL
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Découvrez les 7 meilleurs joueurs de chaque équipe
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("Chargement des équipes..."):
        teams = api.get_all_teams()

    if teams:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🔵 Conférence Est")
            est_teams = [t for t in teams if t['conference'] == 'Est']
            selected_team_est = st.selectbox(
                "Sélectionnez une équipe",
                options=[t['abbrev'] for t in est_teams],
                format_func=lambda x: next(t['name'] for t in est_teams if t['abbrev'] == x),
                key="est"
            )

        with col2:
            st.markdown("### 🔴 Conférence Ouest")
            ouest_teams = [t for t in teams if t['conference'] == 'Ouest']
            selected_team_ouest = st.selectbox(
                "Sélectionnez une équipe",
                options=[t['abbrev'] for t in ouest_teams],
                format_func=lambda x: next(t['name'] for t in ouest_teams if t['abbrev'] == x),
                key="ouest"
            )

        st.markdown("---")

        tab1, tab2 = st.tabs([
            next(t['name'] for t in est_teams if t['abbrev'] == selected_team_est),
            next(t['name'] for t in ouest_teams if t['abbrev'] == selected_team_ouest)
        ])

        def display_team_stats(team_code, teams_list):
            team_info = next(t for t in teams_list if t['abbrev'] == team_code)

            st.markdown(f"## {team_info['name']}")
            st.markdown(f"**Division**: {team_info['division']} | **Conférence**: {team_info['conference']}")

            with st.spinner(f"Chargement des joueurs de {team_info['name']}..."):
                top_players = api.get_team_top_players(team_code, top_n=7)

                if top_players:
                    st.markdown("### 🌟 Top 7 Meilleurs Joueurs")

                    for idx, player in enumerate(top_players, 1):
                        st.markdown(f"""
                        <div class="player-card" style="display: flex; align-items: center; gap: 20px;">
                            <div style="flex-shrink: 0;">
                                {'<img src="' + player['Photo'] + '" style="width: 100px; height: 100px; border-radius: 50%; object-fit: cover; border: 3px solid #667eea; box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);">' if player['Photo'] else '<div style="width: 100px; height: 100px; border-radius: 50%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; color: white; font-size: 2rem; font-weight: bold; border: 3px solid #667eea; box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);">#' + str(idx) + '</div>'}
                            </div>
                            <div style="flex-grow: 1;">
                                <h3 style="margin: 0; color: #e0e0e0; font-size: 1.4rem;">{player['Nom']}</h3>
                                <p style="margin: 5px 0; font-size: 1.1rem;">
                                    {position_badge(player['Position'])}
                                    <span style="color: #999; margin-left: 10px;">{player['MJ']} matchs</span>
                                </p>
                                <div style="margin-top: 10px; display: flex; gap: 15px; flex-wrap: wrap;">
                                    <div class="tooltip-container" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 8px 16px; border-radius: 10px;">
                                        <strong style="font-size: 1.5rem;">{player['Points']}</strong>
                                        <span style="font-size: 0.9rem; opacity: 0.9;"> Points</span>
                                        <span class="tooltip-text">{get_stat_tooltip('Points')}</span>
                                    </div>
                                    <div class="tooltip-container" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 8px 16px; border-radius: 10px;">
                                        <strong>{player['Buts']}</strong> Buts
                                        <span class="tooltip-text">{get_stat_tooltip('Buts')}</span>
                                    </div>
                                    <div class="tooltip-container" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); color: white; padding: 8px 16px; border-radius: 10px;">
                                        <strong>{player['Passes']}</strong> Passes
                                        <span class="tooltip-text">{get_stat_tooltip('Passes')}</span>
                                    </div>
                                    <div class="tooltip-container" style="background: linear-gradient(135deg, #434343 0%, #000000 100%); color: white; padding: 8px 16px; border-radius: 10px;">
                                        <strong>{player['+/-']:+d}</strong> +/-
                                        <span class="tooltip-text">{get_stat_tooltip('+/-')}</span>
                                    </div>
                                </div>
                                <p style="margin-top: 10px; color: #999; font-size: 0.9rem;">
                                    <span class="tooltip-container">{player['Tirs']} tirs<span class="tooltip-text">{get_stat_tooltip('Tirs')}</span></span> •
                                    <span class="tooltip-container">{player['% Tir']}% efficacité<span class="tooltip-text">{get_stat_tooltip('% Tir')}</span></span> •
                                    <span class="tooltip-container">{player['Temps/Match']}<span class="tooltip-text">{get_stat_tooltip('Temps/Match')}</span></span>
                                </p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                        st.markdown("---")

                    st.markdown("### 📊 Tableau récapitulatif")

                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                                padding: 12px; border-radius: 10px; margin-bottom: 15px; text-align: center; font-size: 0.9rem;">
                        <strong style="color: #e0e0e0;">Légende:</strong>
                        <span style="color: #e0e0e0;">
                            {tooltip('Position', 'C=Centre, L=Ailier gauche, R=Ailier droit, D=Défenseur')} •
                            {tooltip('MJ', get_stat_tooltip('MJ'))} •
                            {tooltip('Buts', get_stat_tooltip('Buts'))} •
                            {tooltip('Passes', get_stat_tooltip('Passes'))} •
                            {tooltip('Points', get_stat_tooltip('Points'))} •
                            {tooltip('+/-', get_stat_tooltip('+/-'))} •
                            {tooltip('Tirs', get_stat_tooltip('Tirs'))} •
                            {tooltip('% Tir', get_stat_tooltip('% Tir'))}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)

                    players_df = pd.DataFrame(top_players)
                    st.dataframe(
                        players_df[['Nom', 'Position', 'MJ', 'Buts', 'Passes', 'Points', '+/-', 'Tirs', '% Tir']],
                        hide_index=True,
                        use_container_width=True
                    )
                else:
                    st.warning(f"Aucune statistique disponible pour {team_info['name']}")

        with tab1:
            display_team_stats(selected_team_est, teams)

        with tab2:
            display_team_stats(selected_team_ouest, teams)
    else:
        st.error("Impossible de charger la liste des équipes")

elif page == "⭐ Stats Joueurs":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(79, 172, 254, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            ⭐ Meilleurs marqueurs NHL
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Classement général des meilleurs joueurs de la ligue
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info("⏳ Cette page charge les statistiques de toutes les équipes. Cela peut prendre quelques secondes...")

    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                padding: 20px; border-radius: 15px; margin-bottom: 20px;">
        <h3 style="margin-top: 0; color: #e0e0e0;">⚙️ Filtres de recherche</h3>
        <p style="color: #ccc; margin-bottom: 0;">
            Personnalisez votre recherche des meilleurs joueurs de la NHL
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        limit = st.selectbox("📊 Nombre de joueurs à afficher", [10, 25, 50, 100], index=2)

    with col2:
        st.markdown(f"""
        <p style="font-size: 14px; margin-bottom: 5px;">
            {tooltip('🏒 Position', 'C=Centre, L=Ailier gauche, R=Ailier droit, D=Défenseur')}
        </p>
        """, unsafe_allow_html=True)
        position_filter = st.selectbox("Position", ["Toutes", "C", "L", "R", "D"], label_visibility="collapsed")

    with col3:
        st.markdown(f"""
        <p style="font-size: 14px; margin-bottom: 5px;">
            {tooltip('🎯 Matchs minimum', 'Exclut les joueurs ayant joué moins de matchs')}
        </p>
        """, unsafe_allow_html=True)
        min_games = st.number_input("Matchs minimum", min_value=0, max_value=82, value=5, label_visibility="collapsed")

    if st.button("🔍 Charger les statistiques", use_container_width=True, type="primary"):
        with st.spinner("Chargement des statistiques de toute la ligue..."):
            top_scorers = api.get_league_top_scorers(limit=limit)

            if top_scorers:
                if position_filter != "Toutes":
                    top_scorers = [p for p in top_scorers if p['Position'] == position_filter]

                top_scorers = [p for p in top_scorers if p['MJ'] >= min_games]

                st.success(f"✅ {len(top_scorers)} joueurs trouvés")

                if len(top_scorers) >= 3:
                    st.markdown("### 🏆 Top 3 des meilleurs marqueurs")
                    col1, col2, col3 = st.columns(3)

                    medals = ["🥇", "🥈", "🥉"]
                    podium_classes = ["gold", "silver", "bronze"]
                    cols = [col1, col2, col3]

                    for idx, (medal, podium_class, col) in enumerate(zip(medals, podium_classes, cols)):
                        with col:
                            player = top_scorers[idx]
                            st.markdown(f"""
                            <div class="podium-card {podium_class}">
                                <h2 style="text-align: center; margin: 0; font-size: 3rem;">{medal}</h2>
                                <h3 style="text-align: center; color: #e0e0e0; margin: 15px 0; font-size: 1.3rem;">{player['Nom']}</h3>
                                <p style="text-align: center; margin: 10px 0; font-size: 1.1rem; color: #e0e0e0;">
                                    <strong>{player['Équipe']}</strong> | {position_badge(player['Position'])}
                                </p>
                                <h1 style="text-align: center; margin: 15px 0; font-size: 2.5rem; color: #667eea;">
                                    <span class="tooltip-container">
                                        {player['Points']}
                                        <span class="tooltip-text">{get_stat_tooltip('Points')}</span>
                                    </span>
                                    <span style="font-size: 1rem; color: #999;">PTS</span>
                                </h1>
                                <p style="text-align: center; color: #ccc; margin: 10px 0; font-size: 1.1rem;">
                                    <span class="tooltip-container">{player['Buts']}<span class="tooltip-text">{get_stat_tooltip('Buts')}</span></span> Buts |
                                    <span class="tooltip-container">{player['Passes']}<span class="tooltip-text">{get_stat_tooltip('Passes')}</span></span> Passes
                                </p>
                                <p style="text-align: center; color: #999; margin: 5px 0; font-size: 0.9rem;">
                                    <span class="tooltip-container">{player['MJ']} matchs<span class="tooltip-text">{get_stat_tooltip('MJ')}</span></span> |
                                    <span class="tooltip-container">+/- : {player['+/-']:+d}<span class="tooltip-text">{get_stat_tooltip('+/-')}</span></span>
                                </p>
                            </div>
                            """, unsafe_allow_html=True)

                            if player['Photo']:
                                st.image(player['Photo'], width=150)

                st.markdown("---")

                st.markdown("### 📊 Classement complet")

                st.markdown(f"""
                <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                            padding: 12px; border-radius: 10px; margin-bottom: 15px; text-align: center; font-size: 0.9rem;">
                    <strong style="color: #e0e0e0;">Légende des statistiques:</strong>
                    <span style="color: #e0e0e0;">
                        {tooltip('Position', 'C=Centre, L=Ailier gauche, R=Ailier droit, D=Défenseur')} •
                        {tooltip('MJ', get_stat_tooltip('MJ'))} •
                        {tooltip('Buts', get_stat_tooltip('Buts'))} •
                        {tooltip('Passes', get_stat_tooltip('Passes'))} •
                        {tooltip('Points', get_stat_tooltip('Points'))} •
                        {tooltip('+/-', get_stat_tooltip('+/-'))} •
                        {tooltip('Tirs', get_stat_tooltip('Tirs'))} •
                        {tooltip('% Tir', get_stat_tooltip('% Tir'))}
                    </span>
                </div>
                """, unsafe_allow_html=True)

                scorers_df = pd.DataFrame(top_scorers)
                scorers_df.insert(0, 'Rang', range(1, len(scorers_df) + 1))

                st.dataframe(
                    scorers_df[['Rang', 'Nom', 'Équipe', 'Position', 'MJ', 'Buts', 'Passes', 'Points', '+/-', 'Tirs', '% Tir']],
                    hide_index=True,
                    use_container_width=True,
                    height=600
                )

                col1, col2, col3 = st.columns(3)

                with col1:
                    top_goal_scorer = max(top_scorers, key=lambda x: x['Buts'])
                    st.metric(
                        "🎯 Meilleur buteur",
                        top_goal_scorer['Nom'],
                        f"{top_goal_scorer['Buts']} buts"
                    )

                with col2:
                    top_assist = max(top_scorers, key=lambda x: x['Passes'])
                    st.metric(
                        "🎁 Meilleur passeur",
                        top_assist['Nom'],
                        f"{top_assist['Passes']} passes"
                    )

                with col3:
                    avg_points = sum(p['Points'] for p in top_scorers) / len(top_scorers)
                    st.metric(
                        "📈 Moyenne de points",
                        f"{avg_points:.1f}",
                        "Top joueurs"
                    )
            else:
                st.error("Impossible de charger les statistiques")

elif page == "🥅 Gardiens":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #f5576c 0%, #667eea 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(245, 87, 108, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            🥅 Statistiques des gardiens NHL
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Les meilleurs gardiens de la ligue
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info("⏳ Chargement des statistiques de tous les gardiens...")

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, rgba(245, 87, 108, 0.3) 0%, rgba(102, 126, 234, 0.3) 100%);
                padding: 20px; border-radius: 15px; margin-bottom: 20px;">
        <h3 style="color: #e0e0e0; margin-top: 0;">📖 Légende des statistiques</h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; color: #ccc;">
            <div class="tooltip-container">
                <strong>MJ</strong> : Matchs Joués
                <span class="tooltip-text">Nombre total de matchs disputés par le gardien</span>
            </div>
            <div class="tooltip-container">
                <strong>Départs</strong> : Matchs commencés comme gardien partant
                <span class="tooltip-text">Nombre de fois où le gardien a débuté le match</span>
            </div>
            <div class="tooltip-container">
                <strong>V/D/DP</strong> : Victoires / Défaites / Défaites en prolongation
                <span class="tooltip-text">Résultats des matchs du gardien</span>
            </div>
            <div class="tooltip-container">
                <strong>MOY</strong> : Moyenne de buts alloués
                <span class="tooltip-text">Calcul : (Buts contre × 60) / Minutes jouées. Plus c'est bas, mieux c'est !</span>
            </div>
            <div class="tooltip-container">
                <strong>% Arrêts</strong> : Pourcentage d'arrêts
                <span class="tooltip-text">Calcul : Arrêts / Tirs contre. Un bon gardien est au-dessus de .910</span>
            </div>
            <div class="tooltip-container">
                <strong>Blanchissages</strong> : Matchs sans accorder de but
                <span class="tooltip-text">Nombre de matchs où le gardien n'a pas accordé de but (shutout)</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])
    with col1:
        limit = st.selectbox("Nombre de gardiens", [10, 20, 50, 100], index=1)
    with col2:
        min_games = st.number_input("Matchs minimum", min_value=0, max_value=82, value=3)

    if st.button("🔍 Charger les gardiens", use_container_width=True, type="primary"):
        with st.spinner("Chargement..."):
            goalies = api.get_all_goalies(limit=limit)
            goalies = [g for g in goalies if g['MJ'] >= min_games]

            if goalies:
                st.success(f"✅ {len(goalies)} gardiens trouvés")

                if len(goalies) >= 3:
                    st.markdown("### 🏆 Top 3 des gardiens")
                    col1, col2, col3 = st.columns(3)

                    medals = ["🥇", "🥈", "🥉"]
                    colors = ["#FFD700", "#C0C0C0", "#CD7F32"]
                    cols = [col1, col2, col3]

                    for idx, (medal, color, col) in enumerate(zip(medals, colors, cols)):
                        with col:
                            goalie = goalies[idx]
                            st.markdown(f"""
                            <div class="podium-card" style="border-color: {color};">
                                <h2 style="text-align: center; margin: 0; font-size: 3rem;">{medal}</h2>
                                <h3 style="text-align: center; color: #e0e0e0; margin: 15px 0;">{goalie['Nom']}</h3>
                                <p style="text-align: center; margin: 10px 0; font-size: 1.1rem; color: #e0e0e0;">
                                    <strong>{goalie['Équipe']}</strong>
                                </p>
                                <h1 style="text-align: center; margin: 15px 0; font-size: 2.5rem; color: #667eea;">
                                    {goalie['% Arrêts']:.3f}
                                    <span style="font-size: 1rem; color: #999;">%</span>
                                </h1>
                                <p style="text-align: center; color: #ccc; margin: 10px 0;">
                                    MOY: {goalie['MOY']} | V: {goalie['V']}
                                </p>
                                <p style="text-align: center; color: #999; margin: 5px 0; font-size: 0.9rem;">
                                    {goalie['MJ']} matchs | {goalie['Blanchissages']} blanchissages
                                </p>
                            </div>
                            """, unsafe_allow_html=True)

                            if goalie['Photo']:
                                st.image(goalie['Photo'], width=150)

                st.markdown("---")

                st.markdown("### 📊 Classement complet")
                df = pd.DataFrame(goalies)
                df.insert(0, 'Rang', range(1, len(df) + 1))

                st.dataframe(
                    df[['Rang', 'Nom', 'Équipe', 'MJ', 'Départs', 'V', 'D', 'DP', 'MOY', '% Arrêts', 'Blanchissages']],
                    hide_index=True,
                    use_container_width=True,
                    height=600
                )

                col1, col2, col3 = st.columns(3)
                with col1:
                    best_save = max(goalies, key=lambda x: x['% Arrêts'])
                    st.metric("🛡️ Meilleur % arrêts", best_save['Nom'], f"{best_save['% Arrêts']:.3f}")
                with col2:
                    best_avg = min([g for g in goalies if g['MJ'] >= 5], key=lambda x: x['MOY'])
                    st.metric("⭐ Meilleure MOY", best_avg['Nom'], f"{best_avg['MOY']}")
                with col3:
                    best_shutouts = max(goalies, key=lambda x: x['Blanchissages'])
                    st.metric("🚫 Plus de blanchissages", best_shutouts['Nom'], f"{best_shutouts['Blanchissages']}")

                avg_save_pct = sum(g['% Arrêts'] for g in goalies) / len(goalies)
                avg_moy = sum(g['MOY'] for g in goalies) / len(goalies)
                elite_goalies = [g for g in goalies if g['% Arrêts'] >= 0.920]

                st.markdown("---")
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, rgba(245, 87, 108, 0.3) 0%, rgba(102, 126, 234, 0.3) 100%);
                            padding: 20px; border-radius: 15px; margin: 20px 0;">
                    <h3 style="color: #e0e0e0; margin-top: 0;">💡 Analyse des gardiens</h3>
                    <p style="color: #ccc; font-size: 1.1rem;">
                        🔥 <strong style="color: #4facfe;">{best_save['Nom']}</strong> domine avec un % d'arrêts exceptionnel de <strong>{best_save['% Arrêts']:.3f}</strong>.
                    </p>
                    <p style="color: #ccc;">
                        ⭐ <strong style="color: #00f2fe;">{best_avg['Nom']}</strong> affiche la meilleure moyenne de buts alloués à <strong>{best_avg['MOY']}</strong>.
                    </p>
                    <p style="color: #999; font-size: 0.95rem; margin-top: 15px;">
                        📊 Statistiques moyennes : {avg_save_pct:.3f} % d'arrêts | {avg_moy:.2f} MOY
                        <br>
                        🏆 {len(elite_goalies)} gardiens élites avec un % d'arrêts ≥ .920
                        <br>
                        🎯 Un bon gardien NHL maintient généralement un % d'arrêts entre .910 et .920
                    </p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error("Aucun gardien trouvé")

elif page == "📊 Graphiques":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #00f2fe 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            📊 Visualisations & Analyses
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Graphiques interactifs et tendances
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("Chargement des données..."):
        teams_data = api.get_standings_with_l10()

    if teams_data:
        st.markdown("### 🔥 Forme récente (10 derniers matchs)")

        teams_df = pd.DataFrame(teams_data)
        teams_df['l10_points'] = teams_df['l10_wins'] * 2 + teams_df['l10_otLosses']
        teams_df = teams_df.sort_values('l10_points', ascending=False)

        fig_l10 = go.Figure()
        fig_l10.add_trace(go.Bar(
            x=teams_df['abbrev'][:15],
            y=teams_df['l10_points'][:15],
            marker=dict(
                color=teams_df['l10_points'][:15],
                colorscale='RdYlGn',
                showscale=True
            ),
            text=teams_df['l10_points'][:15],
            textposition='auto',
        ))
        fig_l10.update_layout(
            title="Top 15 - Points sur les 10 derniers matchs",
            xaxis_title="Équipe",
            yaxis_title="Points",
            template="plotly_dark",
            height=500
        )
        st.plotly_chart(fig_l10, use_container_width=True)

        best_form = teams_df.iloc[0]
        worst_form = teams_df.iloc[-1]
        avg_l10 = teams_df['l10_points'].mean()

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                    padding: 20px; border-radius: 15px; margin: 20px 0;">
            <h3 style="color: #e0e0e0; margin-top: 0;">💡 Analyse de la forme récente</h3>
            <p style="color: #ccc; font-size: 1.1rem;">
                🔥 <strong style="color: #4facfe;">{best_form['name']}</strong> est l'équipe la plus en forme avec <strong>{best_form['l10_points']} points</strong> sur ses 10 derniers matchs ({best_form['l10_wins']} victoires).
            </p>
            <p style="color: #ccc;">
                ❄️ <strong style="color: #f5576c;">{worst_form['name']}</strong> traverse une période difficile avec seulement <strong>{worst_form['l10_points']} points</strong>.
            </p>
            <p style="color: #999; font-size: 0.95rem; margin-top: 15px;">
                📊 Moyenne de la ligue : {avg_l10:.1f} points sur 10 matchs
                <br>
                💪 Les équipes au-dessus de cette moyenne sont en bonne forme, celles en dessous doivent se ressaisir.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 📈 Performance Domicile vs Extérieur")

        selected_conf = st.selectbox("Conférence", ["Toutes", "Est", "Ouest"])
        if selected_conf != "Toutes":
            filtered_df = teams_df[teams_df['conference'] == selected_conf]
        else:
            filtered_df = teams_df

        fig_home_away = go.Figure()
        fig_home_away.add_trace(go.Scatter(
            x=filtered_df['homeWins'],
            y=filtered_df['roadWins'],
            mode='markers+text',
            text=filtered_df['abbrev'],
            textposition='top center',
            marker=dict(
                size=filtered_df['points'] / 2,
                color=filtered_df['points'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Points")
            ),
            hovertemplate='<b>%{text}</b><br>Domicile: %{x}<br>Extérieur: %{y}<extra></extra>'
        ))
        fig_home_away.add_trace(go.Scatter(
            x=[0, max(filtered_df['homeWins'])],
            y=[0, max(filtered_df['homeWins'])],
            mode='lines',
            line=dict(dash='dash', color='gray'),
            showlegend=False
        ))
        fig_home_away.update_layout(
            title="Victoires Domicile vs Extérieur",
            xaxis_title="Victoires à domicile",
            yaxis_title="Victoires à l'extérieur",
            template="plotly_dark",
            height=600
        )
        st.plotly_chart(fig_home_away, use_container_width=True)

        filtered_df['home_adv'] = filtered_df['homeWins'] - filtered_df['roadWins']
        best_home = filtered_df.nlargest(1, 'home_adv').iloc[0]
        best_road = filtered_df.nsmallest(1, 'home_adv').iloc[0]
        balanced = filtered_df[abs(filtered_df['home_adv']) <= 1]

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(79, 172, 254, 0.3) 0%, rgba(0, 242, 254, 0.3) 100%);
                    padding: 20px; border-radius: 15px; margin: 20px 0;">
            <h3 style="color: #e0e0e0; margin-top: 0;">💡 Analyse Domicile vs Extérieur</h3>
            <p style="color: #ccc;">
                🏠 <strong style="color: #4facfe;">{best_home['name']}</strong> domine à domicile avec {best_home['homeWins']} victoires contre {best_home['roadWins']} à l'extérieur.
                <br>
                ✈️ <strong style="color: #00f2fe;">{best_road['name']}</strong> performe mieux à l'extérieur ({best_road['roadWins']} victoires) qu'à domicile ({best_road['homeWins']}).
            </p>
            <p style="color: #999; font-size: 0.95rem; margin-top: 15px;">
                ⚖️ {len(balanced)} équipes ont un équilibre parfait (≤1 victoire d'écart entre domicile et extérieur).
                <br>
                📍 Les points au-dessus de la ligne grise sont des équipes plus fortes à domicile, en dessous ce sont des équipes performantes à l'extérieur.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 🗺️ Heatmap Performance par Division")

        divisions = teams_df['division'].unique()
        div_stats = []
        for div in divisions:
            div_teams = teams_df[teams_df['division'] == div]
            div_stats.append({
                'Division': div,
                'Points moyens': div_teams['points'].mean(),
                'Diff buts moyen': div_teams['goalDiff'].mean(),
                'Victoires moyennes': div_teams['wins'].mean()
            })

        div_df = pd.DataFrame(div_stats)

        fig_heatmap = go.Figure(data=go.Heatmap(
            z=[div_df['Points moyens'], div_df['Victoires moyennes'], div_df['Diff buts moyen']],
            x=div_df['Division'],
            y=['Points moyens', 'Victoires moyennes', 'Diff buts moyen'],
            colorscale='RdYlGn',
            text=[[f"{val:.1f}" for val in div_df['Points moyens']],
                  [f"{val:.1f}" for val in div_df['Victoires moyennes']],
                  [f"{val:.1f}" for val in div_df['Diff buts moyen']]],
            texttemplate='%{text}',
            textfont={"size": 16}
        ))
        fig_heatmap.update_layout(
            title="Performance moyenne par division",
            template="plotly_dark",
            height=400
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)

        best_div = div_df.nlargest(1, 'Points moyens').iloc[0]
        worst_div = div_df.nsmallest(1, 'Points moyens').iloc[0]

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(245, 87, 108, 0.3) 0%, rgba(240, 147, 251, 0.3) 100%);
                    padding: 20px; border-radius: 15px; margin: 20px 0;">
            <h3 style="color: #e0e0e0; margin-top: 0;">💡 Analyse par division</h3>
            <p style="color: #ccc; font-size: 1.1rem;">
                👑 La division <strong style="color: #4facfe;">{best_div['Division']}</strong> domine avec {best_div['Points moyens']:.1f} points en moyenne par équipe.
            </p>
            <p style="color: #ccc;">
                📉 La division <strong style="color: #f5576c;">{worst_div['Division']}</strong> est en difficulté avec {worst_div['Points moyens']:.1f} points de moyenne.
            </p>
            <p style="color: #999; font-size: 0.95rem; margin-top: 15px;">
                🎯 Les couleurs vertes indiquent les meilleures performances, les rouges les plus faibles.
                <br>
                📊 Un différentiel de buts positif est souvent corrélé à plus de points au classement.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 📊 Distribution des points")

        fig_dist = go.Figure()
        fig_dist.add_trace(go.Histogram(
            x=teams_df[teams_df['conference'] == 'Est']['points'],
            name='Est',
            opacity=0.7,
            marker_color='#4facfe'
        ))
        fig_dist.add_trace(go.Histogram(
            x=teams_df[teams_df['conference'] == 'Ouest']['points'],
            name='Ouest',
            opacity=0.7,
            marker_color='#f5576c'
        ))
        fig_dist.update_layout(
            title="Distribution des points par conférence",
            xaxis_title="Points",
            yaxis_title="Nombre d'équipes",
            barmode='overlay',
            template="plotly_dark",
            height=400
        )
        st.plotly_chart(fig_dist, use_container_width=True)

        est_avg = teams_df[teams_df['conference'] == 'Est']['points'].mean()
        ouest_avg = teams_df[teams_df['conference'] == 'Ouest']['points'].mean()
        diff_conf = abs(est_avg - ouest_avg)
        stronger_conf = "Est" if est_avg > ouest_avg else "Ouest"

        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(0, 242, 254, 0.3) 100%);
                    padding: 20px; border-radius: 15px; margin: 20px 0;">
            <h3 style="color: #e0e0e0; margin-top: 0;">💡 Comparaison des conférences</h3>
            <p style="color: #ccc; font-size: 1.1rem;">
                🏆 La conférence <strong style="color: #4facfe;">{stronger_conf}</strong> est légèrement plus forte avec {diff_conf:.1f} points d'écart en moyenne.
            </p>
            <p style="color: #ccc;">
                📊 Conférence Est : {est_avg:.1f} points de moyenne
                <br>
                📊 Conférence Ouest : {ouest_avg:.1f} points de moyenne
            </p>
            <p style="color: #999; font-size: 0.95rem; margin-top: 15px;">
                ⚖️ Plus la distribution est étalée, plus il y a d'écart entre les meilleures et les pires équipes de la conférence.
            </p>
        </div>
        """, unsafe_allow_html=True)

elif page == "⚖️ Comparaison":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #f093fb 0%, #764ba2 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(240, 147, 251, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            ⚖️ Comparaison de joueurs
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Comparez jusqu'à 3 joueurs côte à côte
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info("Sélectionnez 2 ou 3 joueurs pour les comparer")

    col1, col2, col3 = st.columns(3)

    with st.spinner("Chargement des joueurs..."):
        all_players = api.get_league_top_scorers(limit=200)

    with col1:
        st.markdown("#### Joueur 1")
        player1 = st.selectbox(
            "Joueur 1",
            options=range(len(all_players)),
            format_func=lambda x: f"{all_players[x]['Nom']} ({all_players[x]['Équipe']})",
            key="p1",
            label_visibility="collapsed"
        )

    with col2:
        st.markdown("#### Joueur 2")
        player2 = st.selectbox(
            "Joueur 2",
            options=range(len(all_players)),
            format_func=lambda x: f"{all_players[x]['Nom']} ({all_players[x]['Équipe']})",
            key="p2",
            label_visibility="collapsed"
        )

    with col3:
        st.markdown("#### Joueur 3 (optionnel)")
        compare_3 = st.checkbox("Ajouter un 3e joueur")
        player3 = None
        if compare_3:
            player3 = st.selectbox(
                "Joueur 3",
                options=range(len(all_players)),
                format_func=lambda x: f"{all_players[x]['Nom']} ({all_players[x]['Équipe']})",
                key="p3",
                label_visibility="collapsed"
            )

    if st.button("⚖️ Comparer", use_container_width=True, type="primary"):
        players_to_compare = [all_players[player1], all_players[player2]]
        if compare_3 and player3 is not None:
            players_to_compare.append(all_players[player3])

        st.markdown("### 🆚 Face à face")

        if len(players_to_compare) == 2:
            col_left, col_vs, col_right = st.columns([5, 1, 5])

            with col_left:
                p = players_to_compare[0]
                st.markdown(f"""
                <div class="player-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); text-align: center; padding: 30px;">
                    <img src="{p['Photo']}" style="width: 150px; height: 150px; border-radius: 50%; object-fit: cover; border: 4px solid white; margin-bottom: 20px;">
                    <h2 style="color: white; margin: 10px 0;">{p['Nom']}</h2>
                    <p style="color: rgba(255,255,255,0.9); font-size: 1.2rem; margin: 5px 0;">{p['Équipe']} | {position_badge(p['Position'])}</p>
                    <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 15px; margin-top: 20px;">
                        <div style="margin: 15px 0;">
                            <span style="font-size: 3rem; font-weight: bold; color: white;">{p['Points']}</span>
                            <p style="margin: 5px 0; color: rgba(255,255,255,0.9);">Points</p>
                        </div>
                        <div style="display: flex; justify-content: space-around; margin-top: 20px;">
                            <div>
                                <p style="font-size: 2rem; font-weight: bold; color: white; margin: 0;">{p['Buts']}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0;">Buts</p>
                            </div>
                            <div>
                                <p style="font-size: 2rem; font-weight: bold; color: white; margin: 0;">{p['Passes']}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0;">Passes</p>
                            </div>
                        </div>
                        <div style="display: flex; justify-content: space-around; margin-top: 20px; padding-top: 20px; border-top: 1px solid rgba(255,255,255,0.3);">
                            <div>
                                <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['+/-']:+d}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.9rem;">+/-</p>
                            </div>
                            <div>
                                <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['Tirs']}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.9rem;">Tirs</p>
                            </div>
                            <div>
                                <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['% Tir']}%</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.9rem;">% Tir</p>
                            </div>
                        </div>
                        <p style="margin-top: 20px; color: rgba(255,255,255,0.8); font-size: 0.9rem;">{p['MJ']} matchs joués</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_vs:
                st.markdown("""
                <div style="display: flex; align-items: center; justify-content: center; height: 100%;">
                    <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                                padding: 20px; border-radius: 50%; width: 80px; height: 80px;
                                display: flex; align-items: center; justify-content: center;
                                box-shadow: 0 8px 16px rgba(240, 147, 251, 0.5);">
                        <span style="color: white; font-size: 2rem; font-weight: bold;">VS</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_right:
                p = players_to_compare[1]
                st.markdown(f"""
                <div class="player-card" style="background: linear-gradient(135deg, #f5576c 0%, #f093fb 100%); text-align: center; padding: 30px;">
                    <img src="{p['Photo']}" style="width: 150px; height: 150px; border-radius: 50%; object-fit: cover; border: 4px solid white; margin-bottom: 20px;">
                    <h2 style="color: white; margin: 10px 0;">{p['Nom']}</h2>
                    <p style="color: rgba(255,255,255,0.9); font-size: 1.2rem; margin: 5px 0;">{p['Équipe']} | {position_badge(p['Position'])}</p>
                    <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 15px; margin-top: 20px;">
                        <div style="margin: 15px 0;">
                            <span style="font-size: 3rem; font-weight: bold; color: white;">{p['Points']}</span>
                            <p style="margin: 5px 0; color: rgba(255,255,255,0.9);">Points</p>
                        </div>
                        <div style="display: flex; justify-content: space-around; margin-top: 20px;">
                            <div>
                                <p style="font-size: 2rem; font-weight: bold; color: white; margin: 0;">{p['Buts']}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0;">Buts</p>
                            </div>
                            <div>
                                <p style="font-size: 2rem; font-weight: bold; color: white; margin: 0;">{p['Passes']}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0;">Passes</p>
                            </div>
                        </div>
                        <div style="display: flex; justify-content: space-around; margin-top: 20px; padding-top: 20px; border-top: 1px solid rgba(255,255,255,0.3);">
                            <div>
                                <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['+/-']:+d}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.9rem;">+/-</p>
                            </div>
                            <div>
                                <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['Tirs']}</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.9rem;">Tirs</p>
                            </div>
                            <div>
                                <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['% Tir']}%</p>
                                <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.9rem;">% Tir</p>
                            </div>
                        </div>
                        <p style="margin-top: 20px; color: rgba(255,255,255,0.8); font-size: 0.9rem;">{p['MJ']} matchs joués</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            cols = st.columns(len(players_to_compare))
            colors = [
                "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
                "linear-gradient(135deg, #f5576c 0%, #f093fb 100%)",
                "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
            ]
            for idx, (col, p) in enumerate(zip(cols, players_to_compare)):
                with col:
                    st.markdown(f"""
                    <div class="player-card" style="background: {colors[idx]}; text-align: center; padding: 25px;">
                        <img src="{p['Photo']}" style="width: 120px; height: 120px; border-radius: 50%; object-fit: cover; border: 3px solid white; margin-bottom: 15px;">
                        <h3 style="color: white; margin: 10px 0; font-size: 1.3rem;">{p['Nom']}</h3>
                        <p style="color: rgba(255,255,255,0.9); font-size: 1rem; margin: 5px 0;">{p['Équipe']}</p>
                        <div style="background: rgba(255,255,255,0.2); padding: 15px; border-radius: 10px; margin-top: 15px;">
                            <div style="margin: 10px 0;">
                                <span style="font-size: 2.5rem; font-weight: bold; color: white;">{p['Points']}</span>
                                <p style="margin: 5px 0; color: rgba(255,255,255,0.9); font-size: 0.9rem;">Points</p>
                            </div>
                            <div style="display: flex; justify-content: space-around; margin-top: 15px;">
                                <div>
                                    <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['Buts']}</p>
                                    <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.8rem;">Buts</p>
                                </div>
                                <div>
                                    <p style="font-size: 1.5rem; font-weight: bold; color: white; margin: 0;">{p['Passes']}</p>
                                    <p style="color: rgba(255,255,255,0.9); margin: 5px 0; font-size: 0.8rem;">Passes</p>
                                </div>
                            </div>
                            <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid rgba(255,255,255,0.3);">
                                <p style="color: rgba(255,255,255,0.9); font-size: 0.85rem; margin: 5px 0;">+/- : {p['+/-']:+d} | Tirs : {p['Tirs']}</p>
                                <p style="color: rgba(255,255,255,0.9); font-size: 0.85rem; margin: 5px 0;">% Tir : {p['% Tir']}% | MJ : {p['MJ']}</p>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        diff_p1_p2 = players_to_compare[0]['Points'] - players_to_compare[1]['Points']
        leader_name = players_to_compare[0]['Nom'] if diff_p1_p2 > 0 else players_to_compare[1]['Nom']
        diff_abs = abs(diff_p1_p2)

        st.markdown("---")
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                    padding: 20px; border-radius: 15px; margin: 20px 0;">
            <h3 style="color: #e0e0e0; margin-top: 0;">💡 Analyse comparative</h3>
            <p style="color: #ccc; font-size: 1.1rem;">
                <strong style="color: #667eea;">{leader_name}</strong> mène avec <strong>{diff_abs} points</strong> d'avance.
            </p>
            <p style="color: #ccc;">
                • {players_to_compare[0]['Nom']} : {players_to_compare[0]['Buts']} buts, {players_to_compare[0]['Passes']} passes
                <br>
                • {players_to_compare[1]['Nom']} : {players_to_compare[1]['Buts']} buts, {players_to_compare[1]['Passes']} passes
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 🕸️ Graphique Radar")

        categories = ['Buts', 'Passes', 'Points', 'Tirs', '+/-']

        fig_radar = go.Figure()

        colors = ['#667eea', '#f5576c', '#00f2fe']
        for idx, p in enumerate(players_to_compare):
            max_goals = max([pl['Buts'] for pl in all_players[:50]])
            max_assists = max([pl['Passes'] for pl in all_players[:50]])
            max_points = max([pl['Points'] for pl in all_players[:50]])
            max_shots = max([pl['Tirs'] for pl in all_players[:50]])
            max_pm = max([pl['+/-'] for pl in all_players[:50]])

            values = [
                (p['Buts'] / max_goals) * 100 if max_goals > 0 else 0,
                (p['Passes'] / max_assists) * 100 if max_assists > 0 else 0,
                (p['Points'] / max_points) * 100 if max_points > 0 else 0,
                (p['Tirs'] / max_shots) * 100 if max_shots > 0 else 0,
                ((p['+/-'] + abs(min([pl['+/-'] for pl in all_players[:50]]))) / (max_pm + abs(min([pl['+/-'] for pl in all_players[:50]])))) * 100 if max_pm != 0 else 50
            ]

            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name=p['Nom'],
                line_color=colors[idx]
            ))

        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            template="plotly_dark",
            height=600
        )
        st.plotly_chart(fig_radar, use_container_width=True)

        st.markdown("---")
        st.markdown("### 📈 Comparaison par catégorie")

        stats_to_compare = st.multiselect(
            "Statistiques à comparer",
            ['Buts', 'Passes', 'Points', 'Tirs', '+/-', '% Tir'],
            default=['Buts', 'Passes', 'Points']
        )

        if stats_to_compare:
            fig_bar = go.Figure()
            for stat in stats_to_compare:
                values = [p[stat] for p in players_to_compare]
                fig_bar.add_trace(go.Bar(
                    name=stat,
                    x=[p['Nom'] for p in players_to_compare],
                    y=values,
                    text=values,
                    textposition='auto',
                ))

            fig_bar.update_layout(
                barmode='group',
                template="plotly_dark",
                height=500,
                xaxis_title="Joueur",
                yaxis_title="Valeur"
            )
            st.plotly_chart(fig_bar, use_container_width=True)

elif page == "💰 Analyses Pro":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(255, 215, 0, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            💰 Analyses Professionnelles
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Probabilités, Value Bets & Prédictions
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.warning("⚠️ Ces analyses sont basées sur des modèles statistiques. Elles ne garantissent pas de résultats. Pariez de manière responsable.")

    tabs = st.tabs(["🎯 Prédiction de Match", "💎 Value Betting", "📊 Force des Équipes", "📈 Tendances"])

    with tabs[0]:
        st.markdown("### 🎯 Simulateur de Match")

        with st.spinner("Chargement des équipes..."):
            teams = api.get_all_teams()

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### 🏠 Équipe à domicile")
            home_team = st.selectbox(
                "Domicile",
                [t['abbrev'] for t in teams],
                format_func=lambda x: next(t['name'] for t in teams if t['abbrev'] == x),
                key="home",
                label_visibility="collapsed"
            )

        with col2:
            st.markdown("#### ✈️ Équipe à l'extérieur")
            away_team = st.selectbox(
                "Extérieur",
                [t['abbrev'] for t in teams],
                format_func=lambda x: next(t['name'] for t in teams if t['abbrev'] == x),
                key="away",
                label_visibility="collapsed"
            )

        if st.button("🔮 Générer la prédiction", use_container_width=True, type="primary"):
            with st.spinner("Calcul des probabilités..."):
                prediction = api.predict_match_outcome(home_team, away_team)

                if prediction:
                    st.markdown("---")
                    st.markdown("### 📊 Résultat de la prédiction")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown(f"""
                        <div class="player-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); text-align: center; padding: 30px;">
                            <h2 style="color: white; margin: 0;">🏠 {prediction['home_team']}</h2>
                            <div style="margin: 30px 0;">
                                <h1 style="font-size: 4rem; margin: 0; color: white;">{prediction['home_win_prob']}%</h1>
                                <p style="color: rgba(255,255,255,0.9); font-size: 1.2rem; margin: 10px 0;">Probabilité de victoire</p>
                            </div>
                            <div style="background: rgba(255,255,255,0.2); padding: 15px; border-radius: 10px;">
                                <p style="color: white; margin: 5px 0;">Victoire temps régulier: <strong>{prediction['home_reg_prob']}%</strong></p>
                                <p style="color: white; margin: 5px 0;">Buts attendus: <strong>{prediction['expected_goals_home']}</strong></p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                    with col2:
                        st.markdown(f"""
                        <div class="player-card" style="background: linear-gradient(135deg, #f5576c 0%, #f093fb 100%); text-align: center; padding: 30px;">
                            <h2 style="color: white; margin: 0;">✈️ {prediction['away_team']}</h2>
                            <div style="margin: 30px 0;">
                                <h1 style="font-size: 4rem; margin: 0; color: white;">{prediction['away_win_prob']}%</h1>
                                <p style="color: rgba(255,255,255,0.9); font-size: 1.2rem; margin: 10px 0;">Probabilité de victoire</p>
                            </div>
                            <div style="background: rgba(255,255,255,0.2); padding: 15px; border-radius: 10px;">
                                <p style="color: white; margin: 5px 0;">Victoire temps régulier: <strong>{prediction['away_reg_prob']}%</strong></p>
                                <p style="color: white; margin: 5px 0;">Buts attendus: <strong>{prediction['expected_goals_away']}</strong></p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(255, 215, 0, 0.3) 0%, rgba(255, 165, 0, 0.3) 100%);
                                padding: 25px; border-radius: 15px; margin: 20px 0;">
                        <h3 style="color: #e0e0e0; margin-top: 0;">🎯 Recommandation</h3>
                        <p style="color: #ccc; font-size: 1.2rem;">
                            <strong style="color: #FFD700;">Pronostic : {prediction['recommendation']}</strong>
                        </p>
                        <p style="color: #ccc;">
                            💪 Niveau de confiance : <strong>{prediction['confidence']}</strong>
                            <br>
                            🕐 Probabilité de prolongation : <strong>{prediction['ot_prob']}%</strong>
                        </p>
                        <hr style="border-color: rgba(255,255,255,0.2); margin: 20px 0;">
                        <h4 style="color: #e0e0e0;">🎲 Over/Under 5.5 buts</h4>
                        <p style="color: #ccc;">
                            Total buts attendus : <strong>{prediction['total_expected_goals']}</strong>
                            <br>
                            📈 Over 5.5 : <strong>{prediction['over_5_5_prob']}%</strong> | Under 5.5 : <strong>{prediction['under_5_5_prob']}%</strong>
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error("Impossible de générer la prédiction")

    with tabs[1]:
        st.markdown("### 💎 Calculateur de Value Bet")

        st.markdown("""
        <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                    padding: 20px; border-radius: 15px; margin-bottom: 20px;">
            <h4 style="color: #e0e0e0; margin-top: 0;">📖 Comment ça marche ?</h4>
            <p style="color: #ccc;">
                Un <strong>value bet</strong> est un pari où vos probabilités estimées sont meilleures que celles du bookmaker.
                <br><br>
                <strong>Critère de Kelly</strong> : Méthode mathématique pour optimiser la taille de vos mises et maximiser les gains long terme.
            </p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            true_prob = st.slider("Votre probabilité estimée (%)", 0.0, 100.0, 55.0, 0.1)

        with col2:
            odds = st.number_input("Cote du bookmaker (décimale)", min_value=1.01, max_value=50.0, value=2.0, step=0.01)

        if st.button("💰 Calculer la value", use_container_width=True, type="primary"):
            value_calc = api.calculate_value_bet(true_prob, odds)

            if value_calc:
                rec_color = "#4facfe" if value_calc['recommendation'] == 'MISE' else "#f5576c" if value_calc['recommendation'] == 'PASSE' else "#999"

                st.markdown(f"""
                <div class="player-card" style="background: linear-gradient(135deg, {rec_color} 0%, rgba(26, 26, 46, 0.8) 100%); padding: 30px;">
                    <h2 style="text-align: center; color: white; margin: 0 0 20px 0;">
                        {value_calc['recommendation']}
                    </h2>
                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px;">
                        <div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px;">
                            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">Probabilité réelle</p>
                            <p style="color: white; margin: 5px 0; font-size: 1.8rem; font-weight: bold;">{value_calc['true_probability']}%</p>
                        </div>
                        <div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px;">
                            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">Probabilité implicite</p>
                            <p style="color: white; margin: 5px 0; font-size: 1.8rem; font-weight: bold;">{value_calc['implied_probability']}%</p>
                        </div>
                        <div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px;">
                            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">Edge (avantage)</p>
                            <p style="color: {'#4facfe' if value_calc['edge'] > 0 else '#f5576c'}; margin: 5px 0; font-size: 1.8rem; font-weight: bold;">{value_calc['edge']:+.1f}%</p>
                        </div>
                        <div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px;">
                            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">ROI attendu</p>
                            <p style="color: {'#4facfe' if value_calc['roi_percentage'] > 0 else '#f5576c'}; margin: 5px 0; font-size: 1.8rem; font-weight: bold;">{value_calc['roi_percentage']:+.1f}%</p>
                        </div>
                    </div>
                    <div style="background: rgba(255,255,255,0.2); padding: 20px; border-radius: 10px; margin-top: 20px;">
                        <h3 style="color: white; margin: 0 0 15px 0;">💡 Critère de Kelly</h3>
                        <p style="color: white; font-size: 1.1rem; margin: 0;">
                            Mise recommandée : <strong>{value_calc['kelly_percentage']}%</strong> de votre bankroll
                        </p>
                        <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin: 10px 0 0 0;">
                            Expected Value : <strong>{value_calc['expected_value']:.3f}</strong>
                        </p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("""
                <div style="background: linear-gradient(135deg, rgba(245, 87, 108, 0.3) 0%, rgba(240, 147, 251, 0.3) 100%);
                            padding: 20px; border-radius: 15px; margin-top: 20px;">
                    <h4 style="color: #e0e0e0; margin-top: 0;">⚠️ Conseils professionnels</h4>
                    <ul style="color: #ccc; margin: 0;">
                        <li>Ne misez <strong>jamais</strong> plus de 5% de votre bankroll sur un seul pari</li>
                        <li>Un edge de <strong>+3% minimum</strong> est recommandé pour un value bet</li>
                        <li>Le critère de Kelly peut être agressif, utilisez 1/4 ou 1/2 Kelly pour plus de sécurité</li>
                        <li>Tenez un <strong>registre détaillé</strong> de tous vos paris pour analyser vos performances</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

    with tabs[2]:
        st.markdown("### 📊 Tableau de Force des Équipes")

        with st.spinner("Calcul des indices de force..."):
            teams = api.get_all_teams()
            strengths = []

            for team in teams:
                strength = api.calculate_team_strength(team['abbrev'])
                if strength:
                    strengths.append(strength)

            strengths.sort(key=lambda x: x['strength_score'], reverse=True)
            df_strength = pd.DataFrame(strengths)
            df_strength.insert(0, 'Rang', range(1, len(df_strength) + 1))

            st.markdown("#### 🏆 Top 10 équipes les plus fortes")
            top10 = df_strength.head(10)

            for idx, row in top10.iterrows():
                color = "#4facfe" if row['form_indicator'] in ['Excellent', 'Bon'] else "#FFA500" if row['form_indicator'] == 'Moyen' else "#f5576c"

                st.markdown(f"""
                <div class="match-card" style="display: flex; align-items: center; justify-content: space-between; padding: 20px; margin-bottom: 15px;">
                    <div style="display: flex; align-items: center; gap: 20px; flex: 1;">
                        <div style="background: {color}; width: 50px; height: 50px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; font-weight: bold; color: white;">
                            {row['Rang']}
                        </div>
                        <div style="flex: 1;">
                            <h3 style="margin: 0; color: #e0e0e0;">{row['team']}</h3>
                            <p style="margin: 5px 0; color: #999; font-size: 0.9rem;">Forme: {row['form_indicator']} | {row['l10_win_rate']}% sur 10 matchs</p>
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <p style="font-size: 2rem; font-weight: bold; margin: 0; color: {color};">{row['strength_score']}</p>
                        <p style="margin: 5px 0; color: #999; font-size: 0.8rem;">Indice de force</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("#### 📋 Classement complet")

            st.dataframe(
                df_strength[['Rang', 'team', 'strength_score', 'win_rate', 'l10_win_rate', 'goal_diff_per_game', 'home_win_rate', 'road_win_rate', 'form_indicator']],
                column_config={
                    'team': 'Équipe',
                    'strength_score': st.column_config.NumberColumn('Force', format="%.2f"),
                    'win_rate': st.column_config.NumberColumn('% Victoires', format="%.1f%%"),
                    'l10_win_rate': st.column_config.NumberColumn('% L10', format="%.1f%%"),
                    'goal_diff_per_game': st.column_config.NumberColumn('Diff/Match', format="%.2f"),
                    'home_win_rate': st.column_config.NumberColumn('% Dom.', format="%.1f%%"),
                    'road_win_rate': st.column_config.NumberColumn('% Ext.', format="%.1f%%"),
                    'form_indicator': 'Forme'
                },
                hide_index=True,
                use_container_width=True,
                height=600
            )

    with tabs[3]:
        st.markdown("### 📈 Analyse des Tendances")

        selected_team = st.selectbox(
            "Sélectionnez une équipe",
            [t['abbrev'] for t in teams],
            format_func=lambda x: next(t['name'] for t in teams if t['abbrev'] == x)
        )

        if st.button("📊 Analyser les tendances", use_container_width=True, type="primary"):
            trends = api.get_betting_trends(selected_team)
            strength = api.calculate_team_strength(selected_team)

            if trends and strength:
                momentum_color = "#4facfe" if trends['momentum'] == 'Ascendant' else "#f5576c" if trends['momentum'] == 'Descendant' else "#999"

                # Construire le HTML par concaténation
                html_trends = f'<div class="player-card" style="background: linear-gradient(135deg, {momentum_color} 0%, rgba(26, 26, 46, 0.8) 100%); padding: 30px;">'
                html_trends += f'<h2 style="text-align: center; color: white; margin: 0 0 30px 0;">{trends["team"]}</h2>'

                html_trends += '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 30px;">'
                html_trends += '<div style="background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; text-align: center;">'
                html_trends += '<p style="color: rgba(255,255,255,0.7); margin: 0;">Momentum</p>'
                html_trends += f'<p style="color: white; font-size: 1.8rem; font-weight: bold; margin: 10px 0;">{trends["momentum"]}</p>'
                html_trends += '</div>'
                html_trends += '<div style="background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; text-align: center;">'
                html_trends += '<p style="color: rgba(255,255,255,0.7); margin: 0;">Consistance</p>'
                html_trends += f'<p style="color: white; font-size: 1.8rem; font-weight: bold; margin: 10px 0;">{trends["consistency"]}</p>'
                html_trends += '</div>'
                html_trends += '<div style="background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; text-align: center;">'
                html_trends += '<p style="color: rgba(255,255,255,0.7); margin: 0;">Note Value</p>'
                html_trends += f'<p style="color: white; font-size: 1.8rem; font-weight: bold; margin: 10px 0;">{trends["value_rating"]}/10</p>'
                html_trends += '</div>'
                html_trends += '</div>'

                html_trends += '<div style="background: rgba(255,255,255,0.2); padding: 25px; border-radius: 10px;">'
                html_trends += '<h3 style="color: white; margin: 0 0 20px 0;">📊 Statistiques détaillées</h3>'
                html_trends += '<div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; color: white;">'
                html_trends += '<div>'
                html_trends += f'<p style="margin: 5px 0;"><strong>Forme saison:</strong> {strength["win_rate"]}%</p>'
                html_trends += f'<p style="margin: 5px 0;"><strong>Forme récente:</strong> {strength["l10_win_rate"]}%</p>'
                html_trends += f'<p style="margin: 5px 0;"><strong>Diff buts/match:</strong> {strength["goal_diff_per_game"]:+.2f}</p>'
                html_trends += '</div>'
                html_trends += '<div>'
                html_trends += f'<p style="margin: 5px 0;"><strong>% Domicile:</strong> {strength["home_win_rate"]}%</p>'
                html_trends += f'<p style="margin: 5px 0;"><strong>% Extérieur:</strong> {strength["road_win_rate"]}%</p>'
                html_trends += f'<p style="margin: 5px 0;"><strong>Avantage domicile:</strong> {trends["home_advantage"]:+.1f}%</p>'
                html_trends += '</div>'
                html_trends += '</div>'
                html_trends += '</div>'

                # Ajouter les badges de série si nécessaire
                if trends['hot_streak']:
                    html_trends += '<div style="background: rgba(255, 69, 0, 0.3); padding: 15px; border-radius: 10px; margin-top: 20px; text-align: center;">'
                    html_trends += '<p style="color: white; margin: 0; font-size: 1.2rem;"><strong>🔥 ÉQUIPE EN SÉRIE DE VICTOIRES</strong></p>'
                    html_trends += '</div>'

                if trends['cold_streak']:
                    html_trends += '<div style="background: rgba(30, 144, 255, 0.3); padding: 15px; border-radius: 10px; margin-top: 20px; text-align: center;">'
                    html_trends += '<p style="color: white; margin: 0; font-size: 1.2rem;"><strong>❄️ ÉQUIPE EN DIFFICULTÉ</strong></p>'
                    html_trends += '</div>'

                html_trends += '</div>'

                st.markdown(html_trends, unsafe_allow_html=True)

                momentum_text = "L'équipe est dans une dynamique positive" if trends['momentum'] == 'Ascendant' else "L'équipe traverse une période difficile" if trends['momentum'] == 'Descendant' else 'Performances stables'
                variance_text = "Performances très régulières peu importe le lieu" if trends['variance'] < 10 else "Équipe plus forte à domicile" if trends['home_advantage'] > 10 else "Performances variables"
                value_text = "Excellente opportunité de pari" if trends['value_rating'] >= 7 else "Équipe moyenne, soyez prudent" if trends['value_rating'] >= 5 else "À éviter pour le moment"

                st.markdown(f"""
                <div style="background: linear-gradient(135deg, rgba(255, 215, 0, 0.3) 0%, rgba(255, 165, 0, 0.3) 100%);
                            padding: 20px; border-radius: 15px; margin-top: 20px;">
                    <h4 style="color: #e0e0e0; margin-top: 0;">💡 Interprétation</h4>
                    <ul style="color: #ccc; margin: 0;">
                        <li><strong>Momentum {trends['momentum']}</strong> : {momentum_text}</li>
                        <li><strong>Variance {trends['variance']:.1f}%</strong> : {variance_text}</li>
                        <li><strong>Note value {trends['value_rating']}/10</strong> : {value_text}</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

elif page == "📈 Performance":
    st.markdown("""
    <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                padding: 30px; border-radius: 20px; margin-bottom: 30px; text-align: center;
                animation: fadeInUp 0.8s ease-out; box-shadow: 0 10px 25px rgba(79, 172, 254, 0.3);">
        <h1 style="color: white; margin: 0; font-size: 2.5rem; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">
            📈 Tracking de Performance
        </h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.2rem;">
            Suivi et analyse de nos prédictions
        </p>
    </div>
    """, unsafe_allow_html=True)

    tracker = PredictionTracker()

    # Bouton pour mettre à jour les résultats
    col_update, col_stats = st.columns([1, 2])

    with col_update:
        if st.button("🔄 Mettre à jour les résultats", use_container_width=True, type="primary"):
            with st.spinner("Mise à jour en cours..."):
                results = api.update_results_from_schedule()
                updated_count = 0

                for result in results:
                    success = tracker.save_result(
                        game_id=result['game_id'],
                        winner=result['winner'],
                        score_home=result['home_score'],
                        score_away=result['away_score'],
                        went_to_ot=result['went_to_ot']
                    )
                    if success:
                        updated_count += 1

                st.success(f"✅ {updated_count} résultat(s) mis à jour !")
                st.rerun()

    # Récupérer les statistiques de performance
    stats = tracker.get_performance_stats()

    # Afficher les statistiques principales
    st.markdown("### 📊 Statistiques Globales")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px; border-radius: 15px; text-align: center;">
            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">Total Prédictions</p>
            <p style="color: white; font-size: 2.5rem; font-weight: bold; margin: 10px 0;">{stats['total_predictions']}</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                    padding: 20px; border-radius: 15px; text-align: center;">
            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">Résultats Disponibles</p>
            <p style="color: white; font-size: 2.5rem; font-weight: bold; margin: 10px 0;">{stats['total_results']}</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        color = "#4CAF50" if stats['winner_accuracy'] >= 60 else "#FFA500" if stats['winner_accuracy'] >= 50 else "#f44336"
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {color} 0%, {color}dd 100%);
                    padding: 20px; border-radius: 15px; text-align: center;">
            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">Précision Vainqueur</p>
            <p style="color: white; font-size: 2.5rem; font-weight: bold; margin: 10px 0;">{stats['winner_accuracy']}%</p>
            <p style="color: rgba(255,255,255,0.8); margin: 0; font-size: 0.8rem;">{stats['winner_correct']}/{stats['winner_total']}</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        color_ou = "#4CAF50" if stats['ou_accuracy'] >= 60 else "#FFA500" if stats['ou_accuracy'] >= 50 else "#f44336"
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, {color_ou} 0%, {color_ou}dd 100%);
                    padding: 20px; border-radius: 15px; text-align: center;">
            <p style="color: rgba(255,255,255,0.7); margin: 0; font-size: 0.9rem;">Précision Over/Under</p>
            <p style="color: white; font-size: 2.5rem; font-weight: bold; margin: 10px 0;">{stats['ou_accuracy']}%</p>
            <p style="color: rgba(255,255,255,0.8); margin: 0; font-size: 0.8rem;">{stats['ou_correct']}/{stats['ou_total']}</p>
        </div>
        """, unsafe_allow_html=True)

    # Prédictions en attente
    if stats['pending_results'] > 0:
        st.info(f"⏳ {stats['pending_results']} prédiction(s) en attente de résultats")

    # Statistiques par niveau de confiance
    if stats['confidence_breakdown']:
        st.markdown("### 🎯 Précision par Niveau de Confiance")

        conf_df = pd.DataFrame(stats['confidence_breakdown'])

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=conf_df['confidence'],
            y=conf_df['accuracy'],
            text=conf_df['accuracy'].apply(lambda x: f"{x}%"),
            textposition='auto',
            marker=dict(
                color=conf_df['accuracy'],
                colorscale='RdYlGn',
                cmin=0,
                cmax=100,
                showscale=True,
                colorbar=dict(title="Précision %")
            ),
            hovertemplate='<b>%{x}</b><br>Précision: %{y}%<br>Correct: %{customdata[0]}<br>Total: %{customdata[1]}<extra></extra>',
            customdata=conf_df[['correct', 'total']].values
        ))

        fig.update_layout(
            title="Taux de réussite par niveau de confiance",
            xaxis_title="Niveau de Confiance",
            yaxis_title="Précision (%)",
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e0e0e0'),
            yaxis=dict(range=[0, 100])
        )

        st.plotly_chart(fig, use_container_width=True)

    # Historique des prédictions
    st.markdown("### 📜 Historique des Prédictions")

    all_predictions = tracker.get_all_predictions()

    if not all_predictions.empty:
        # Filtres
        col_f1, col_f2 = st.columns(2)

        with col_f1:
            filter_status = st.selectbox(
                "Filtrer par statut",
                ["Toutes", "Avec résultats", "En attente"]
            )

        with col_f2:
            filter_confidence = st.multiselect(
                "Filtrer par confiance",
                all_predictions['confidence'].unique().tolist(),
                default=all_predictions['confidence'].unique().tolist()
            )

        # Appliquer les filtres
        filtered_df = all_predictions[all_predictions['confidence'].isin(filter_confidence)]

        if filter_status == "Avec résultats":
            filtered_df = filtered_df[filtered_df['actual_winner'].notna()]
        elif filter_status == "En attente":
            filtered_df = filtered_df[filtered_df['actual_winner'].isna()]

        # Afficher le tableau
        for idx, pred in filtered_df.iterrows():
            has_result = pd.notna(pred['actual_winner'])

            # Couleur selon le résultat
            if has_result:
                if pred['prediction_winner_correct'] == 1:
                    bg_color = "rgba(76, 175, 80, 0.2)"
                    status_icon = "✅"
                else:
                    bg_color = "rgba(244, 67, 54, 0.2)"
                    status_icon = "❌"
            else:
                bg_color = "rgba(255, 193, 7, 0.2)"
                status_icon = "⏳"

            with st.expander(f"{status_icon} {pred['date']} - {pred['away_team']} @ {pred['home_team']}"):
                col_pred, col_result = st.columns(2)

                with col_pred:
                    st.markdown("**🔮 Prédiction**")
                    st.markdown(f"- Vainqueur: **{pred['predicted_winner']}** ({pred['home_win_prob']:.1f}% / {pred['away_win_prob']:.1f}%)")
                    st.markdown(f"- Total: **{pred['predicted_over_under']}** ({pred['over_prob']:.1f}% / {pred['under_prob']:.1f}%)")
                    st.markdown(f"- Score attendu: {pred['expected_score_home']:.1f} - {pred['expected_score_away']:.1f}")
                    st.markdown(f"- Confiance: **{pred['confidence']}**")

                with col_result:
                    if has_result:
                        st.markdown("**🏒 Résultat Réel**")
                        st.markdown(f"- Vainqueur: **{pred['actual_winner']}**")
                        st.markdown(f"- Score: {int(pred['actual_score_home'])} - {int(pred['actual_score_away'])}")
                        st.markdown(f"- Total buts: {int(pred['actual_total_goals'])}")
                        st.markdown(f"- Prolongation: {'Oui' if pred['went_to_ot'] else 'Non'}")

                        # Verdict
                        winner_verdict = "✅ Correct" if pred['prediction_winner_correct'] == 1 else "❌ Incorrect"
                        ou_verdict = "✅ Correct" if pred['prediction_ou_correct'] == 1 else "❌ Incorrect"

                        st.markdown(f"**Verdict:** Vainqueur {winner_verdict} | O/U {ou_verdict}")
                    else:
                        st.markdown("**⏳ En attente du résultat**")

    else:
        st.info("Aucune prédiction enregistrée. Les prédictions sont automatiquement sauvegardées depuis la page d'accueil.")

    # Conseils
    st.markdown("---")
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(255, 215, 0, 0.2) 0%, rgba(255, 165, 0, 0.2) 100%);
                padding: 20px; border-radius: 15px;">
        <h4 style="color: #FFD700; margin-top: 0;">💡 Comment ça fonctionne ?</h4>
        <ul style="color: #ccc; margin: 0;">
            <li>Les prédictions sont <strong>automatiquement sauvegardées</strong> lorsque vous consultez la page d'accueil</li>
            <li>Cliquez sur <strong>"Mettre à jour les résultats"</strong> pour récupérer les scores finaux des matchs terminés</li>
            <li>Les statistiques se mettent à jour en temps réel pour mesurer la <strong>performance réelle</strong> du modèle</li>
            <li>Un taux de réussite >60% sur le vainqueur est considéré comme <strong>excellent</strong></li>
            <li>Un taux de réussite >55% sur Over/Under est considéré comme <strong>très bon</strong></li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.markdown("""
<div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white; padding: 30px; border-radius: 15px; text-align: center; margin-top: 30px;
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);">
    <h2 style="margin: 0 0 15px 0; color: white;">🏒 PrediSport NHL</h2>
    <p style="font-size: 1.1rem; margin: 10px 0; opacity: 0.95;">
        Statistiques NHL en temps réel
    </p>
    <div style="display: flex; justify-content: center; gap: 30px; margin-top: 20px; flex-wrap: wrap;">
        <div style="background: rgba(255, 255, 255, 0.2); padding: 10px 20px; border-radius: 10px;">
            💻 Développé avec Streamlit
        </div>
        <div style="background: rgba(255, 255, 255, 0.2); padding: 10px 20px; border-radius: 10px;">
            📡 API NHL Officielle
        </div>
        <div style="background: rgba(255, 255, 255, 0.2); padding: 10px 20px; border-radius: 10px;">
            ⚡ Données en temps réel
        </div>
    </div>
    <p style="margin-top: 20px; font-size: 0.9rem; opacity: 0.8;">
        © 2025 PrediSport - Tous droits réservés
    </p>
</div>
""", unsafe_allow_html=True)
