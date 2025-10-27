import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from datetime import datetime
from api_nhl import api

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
        ["🏠 Accueil", "👥 Équipes", "⭐ Stats Joueurs"],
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
