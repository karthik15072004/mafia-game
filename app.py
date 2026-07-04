import streamlit as st
import pandas as pd
import numpy as np
import random
import time
import os
import sqlite3
from game.engine import initialize_game, check_winner, create_ai_player
from game.day_phase import run_discussion, run_voting
from game.night_phase import run_night_phase
from graphs.plots import get_win_rates_plot, get_strategy_win_rates_plot, get_match_lengths_plot, plot_belief_trajectory
from database.db import log_match, log_players, log_vote, DB_PATH
from ai.bayesian_ai import BayesianAI

# Page Configuration
st.set_page_config(
    page_title="Mafia vs Villagers: Game Theory Simulator",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling Injection
def inject_custom_css():
    st.markdown("""
    <style>
    /* Dark Theme Core */
    .stApp {
        background-color: #0f111a;
        color: #e2e8f0;
    }
    
    /* Force Dark Theme Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #11131c !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] h2 {
        color: #636EFA !important;
    }
    
    /* Title and Header styling */
    h1, h2, h3 {
        color: #636EFA !important;
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 700;
    }
    
    /* Premium Glassmorphic Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        backdrop-filter: blur(4px);
    }
    
    .player-card {
        background: rgba(30, 41, 59, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .player-card.alive {
        border-top: 4px solid #00CC96;
    }
    
    .player-card.dead {
        border-top: 4px solid #EF553B;
        opacity: 0.6;
    }
    
    /* Chat Bubble styling */
    .chat-container {
        max-height: 400px;
        overflow-y: auto;
        padding: 10px;
        background: rgba(15, 23, 42, 0.6);
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .chat-bubble {
        padding: 12px 16px;
        margin-bottom: 12px;
        border-radius: 10px;
        line-height: 1.4;
        font-size: 14px;
        position: relative;
    }
    
    .chat-bubble.mafia {
        background: rgba(239, 85, 59, 0.08);
        border-left: 4px solid #EF553B;
    }
    
    .chat-bubble.town {
        background: rgba(99, 110, 250, 0.08);
        border-left: 4px solid #636EFA;
    }
    
    .chat-bubble.user {
        background: rgba(0, 204, 150, 0.08);
        border-left: 4px solid #00CC96;
    }
    
    .chat-sender {
        font-weight: bold;
        margin-bottom: 4px;
        font-size: 12px;
        color: #a2a7b8;
    }
    
    .chat-role-badge {
        font-size: 10px;
        padding: 2px 6px;
        border-radius: 4px;
        background: rgba(255, 255, 255, 0.1);
        margin-left: 8px;
    }
    
    /* Metrics Widget */
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #00CC96;
    }
    
    /* Custom premium buttons */
    div.stButton > button {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 8px !important;
        padding: 0.5rem 1rem !important;
        font-weight: 600 !important;
        transition: all 0.2s ease-in-out !important;
    }
    div.stButton > button:hover {
        background-color: #334155 !important;
        color: #ffffff !important;
        border-color: #636EFA !important;
        box-shadow: 0 4px 12px rgba(99, 110, 250, 0.25) !important;
    }
    div.stButton > button:active {
        background-color: #0f172a !important;
    }
    </style>
    """, unsafe_allow_html=True)

inject_custom_css()

# Helper: Get Game History for Leaderboard
def get_recent_matches():
    if not os.path.exists(DB_PATH):
        return pd.DataFrame()
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT match_id as ID, winner as Winner, rounds as Rounds, duration as 'Duration (s)'
        FROM matches 
        ORDER BY match_id DESC 
        LIMIT 10
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# Sidebar Navigation
st.sidebar.markdown("<h2 style='text-align: center;'>🕵️ Control Room</h2>", unsafe_allow_html=True)
page = st.sidebar.radio(
    "Go To:",
    ["Home Panel", "Interactive Play", "AI Simulation", "Statistics Dashboard"]
)

# ----------------- PAGE 1: HOME PANEL -----------------
if page == "Home Panel":
    st.title("🕵️ Mafia vs Villagers: AI Espionage Center")
    st.markdown("""
    Welcome to the **Mafia vs Villagers** AI simulation and interactive gaming arena. 
    Test your deduction skills against specialized AI players using Bayesian belief engines, grudge trackers, and self-deflective behaviors in a classic social deduction setup.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="glass-card">
            <h3>🎮 Play Interactive Mode</h3>
            <p>Step into the shoes of a Villager, Doctor, Detective, or Mafia! Play against 5 AI players with distinct strategies and personal agendas. Can you out-deceive the Bayesian updates?</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Interactive Match", key="go_play"):
            st.info("Navigate to 'Interactive Play' in the sidebar to begin!")
            
    with col2:
        st.markdown("""
        <div class="glass-card">
            <h3>🤖 AI Simulation Mode</h3>
            <p>Run a full simulation game where 6 autonomous AI players (incorporating Bayesian, Aggressive, Defensive, and Random strategies) battle it out. Watch their beliefs update in real-time round-by-round.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Launch AI Simulation", key="go_sim"):
            st.info("Navigate to 'AI Simulation' in the sidebar to begin!")

    st.markdown("### 📊 Game Rules & Setup")
    st.markdown("""
    In a standard match of **6 players**:
    * **1 Mafia:** Tasked with eliminating townspeople at night and deflecting suspicion during the day.
    * **3 Villagers:** Common townspeople trying to vote out the Mafia during the day.
    * **1 Doctor:** Can protect one player (including themselves) from being killed at night.
    * **1 Detective:** Can investigate one player's identity each night to reveal if they are Mafia or Town.
    
    * **Winning Conditions:**
      * **Town Wins:** If the Mafia is successfully identified and voted out.
      * **Mafia Wins:** If the number of alive Mafia equals or exceeds the number of alive Town players.
    """)

# ----------------- PAGE 2: INTERACTIVE PLAY -----------------
elif page == "Interactive Play":
    st.title("🎮 Interactive Play Mode")
    
    # Initialize Interactive State
    if 'int_game_started' not in st.session_state:
        st.session_state.int_game_started = False
        st.session_state.int_game_state = None
        st.session_state.int_player_instances = {}
        st.session_state.int_phase = 'setup' # setup, discussion, voting, night, game_over
        st.session_state.int_user_name = "You"
        st.session_state.int_user_vote = None
        st.session_state.int_user_night_target = None
        st.session_state.int_logs = []
        st.session_state.int_belief_history = []

    if st.session_state.int_phase == 'setup':
        st.subheader("Configure Match Settings")
        
        name = st.text_input("Enter your Player Name:", "You")
        
        col1, col2 = st.columns(2)
        with col1:
            role_choice = st.selectbox(
                "Choose Your Role (or choose Random):",
                ["Random", "Mafia", "Villager", "Doctor", "Detective"]
            )
        with col2:
            ai_difficulty = st.selectbox(
                "AI Opponent Mix:",
                ["Balanced (Mix of all strategies)", "Bayesian Supremacy (All Bayesian AIs)", "Aggressive Lobby", "Defensive / Quiet Lobby"]
            )
            
        if st.button("Enter the Town"):
            st.session_state.int_user_name = name
            
            # Setup players and strategies
            players = [name, "Arthur", "Beatrice", "Charles", "Diana", "Ethan"]
            
            # Formulate strategy allocation
            strategies = {name: "Human"}
            ai_strats = ["Random", "Aggressive", "Defensive", "Bayesian"]
            
            if ai_difficulty == "Bayesian Supremacy":
                for p in players[1:]:
                    strategies[p] = "Bayesian"
            elif ai_difficulty == "Aggressive Lobby":
                for p in players[1:]:
                    strategies[p] = "Aggressive"
            elif ai_difficulty == "Defensive / Quiet Lobby":
                for p in players[1:]:
                    strategies[p] = "Defensive"
            else:
                # Balanced mix
                random.shuffle(ai_strats)
                for idx, p in enumerate(players[1:]):
                    # Guarantee at least one Bayesian AI for tracking
                    if idx == 0:
                        strategies[p] = "Bayesian"
                    else:
                        strategies[p] = random.choice(ai_strats)
            
            # Run engine initialization
            game_state, player_instances = initialize_game(players, strategies, user_player=name)
            
            # Force role if specific role chosen
            if role_choice != "Random":
                current_holder = next(p for p, r in game_state['roles'].items() if r == role_choice)
                if current_holder != name:
                    # Swap roles
                    old_user_role = game_state['roles'][name]
                    game_state['roles'][name] = role_choice
                    game_state['roles'][current_holder] = old_user_role
                    # Update instances
                    if current_holder in player_instances:
                        player_instances[current_holder] = create_ai_player(
                            current_holder, 
                            old_user_role, 
                            strategies[current_holder]
                        )
            
            # Update state variables
            st.session_state.int_game_state = game_state
            st.session_state.int_player_instances = player_instances
            st.session_state.int_game_started = True
            st.session_state.int_phase = 'discussion'
            st.session_state.int_logs = ["Game starts! You have been assigned the secret role: " + game_state['roles'][name]]
            st.session_state.int_belief_history = []
            
            # Trigger run of round 1 discussion
            run_discussion(game_state, player_instances)
            
            st.rerun()

    else:
        # Load state
        game_state = st.session_state.int_game_state
        player_instances = st.session_state.int_player_instances
        user_name = st.session_state.int_user_name
        user_role = game_state['roles'][user_name]
        
        # Header - Player Cards
        st.subheader(f"Round {game_state['round']} - Phase: {st.session_state.int_phase.title()}")
        
        cards_cols = st.columns(6)
        for idx, p in enumerate(game_state['players']):
            with cards_cols[idx]:
                is_alive = game_state['alive'][p]
                role_reveal = game_state['roles'][p] if (p == user_name or not is_alive) else "🕵️ Secret"
                status_class = "alive" if is_alive else "dead"
                
                st.markdown(f"""
                <div class="player-card {status_class}">
                    <h4 style="margin: 0; color: white;">{p}</h4>
                    <p style="margin: 5px 0 0 0; font-size: 12px; color: #a2a7b8;">
                        Status: {'🟢 Alive' if is_alive else '🔴 Dead'}<br>
                        Role: <b>{role_reveal}</b>
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
        # Main Layout
        col_left, col_right = st.columns([7, 5])
        
        with col_left:
            # Phase 1: Discussion Display
            if st.session_state.int_phase == 'discussion':
                st.markdown("### 💬 Day Discussion Panel")
                st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
                for sig in game_state['current_signals']:
                    sender = sig['sender']
                    sender_role = game_state['roles'][sender]
                    # Display sender role only if they are the user or dead
                    role_badge = f"<span class='chat-role-badge'>{sender_role}</span>" if (sender == user_name or not game_state['alive'][sender]) else ""
                    
                    bubble_class = "user" if sender == user_name else ("mafia" if sender_role == "Mafia" and not game_state['alive'][sender] else "town")
                    
                    st.markdown(f"""
                    <div class="chat-bubble {bubble_class}">
                        <div class="chat-sender">{sender} {role_badge}</div>
                        <div>{sig['text']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Interactive Input: Human discusses
                st.markdown("#### Send your signal:")
                statement = st.selectbox(
                    "Choose what to announce to the town:",
                    [
                        "I am innocent. We need to work together to find the Mafia.",
                        "I suspect Arthur is behaving strangely.",
                        "I suspect Beatrice is behaving strangely.",
                        "I suspect Charles is behaving strangely.",
                        "I suspect Diana is behaving strangely.",
                        "I suspect Ethan is behaving strangely.",
                        "I think Arthur is clean and innocent.",
                        "I think Beatrice is clean and innocent.",
                        "I think Charles is clean and innocent.",
                        "I think Diana is clean and innocent.",
                        "I think Ethan is clean and innocent."
                    ]
                )
                
                if st.button("Send Discussion Message & Proceed to Vote"):
                    # Record user statement
                    sig_type = "CLAIM_VILLAGER"
                    target = None
                    if "suspect" in statement:
                        sig_type = "ACCUSE"
                        target = statement.split()[2]
                    elif "clean" in statement:
                        sig_type = "DEFEND"
                        target = statement.split()[2]
                        
                    user_signal = {
                        "sender": user_name,
                        "type": sig_type,
                        "target": target,
                        "text": statement
                    }
                    game_state['current_signals'].append(user_signal)
                    
                    # Advance to voting phase
                    st.session_state.int_phase = 'voting'
                    st.rerun()

            # Phase 2: Voting Panel
            elif st.session_state.int_phase == 'voting':
                st.markdown("### 🗳️ Voting Booth")
                
                alive_suspects = [p for p in game_state['players'] if game_state['alive'][p] and p != user_name]
                
                vote_target = st.selectbox(
                    "Select a suspect to vote out:",
                    alive_suspects
                )
                
                if st.button("Cast Vote"):
                    votes, eliminated, is_tie = run_voting(game_state, player_instances, user_vote=vote_target)
                    
                    # Record voting history
                    st.session_state.int_logs.append(f"--- Round {game_state['round']} Voting Results ---")
                    for voter, tgt in votes.items():
                        st.session_state.int_logs.append(f"• {voter} voted for {tgt}")
                        
                    if eliminated:
                        st.session_state.int_logs.append(f"❌ {eliminated} received the most votes and was ELIMINATED! They were a {game_state['roles'][eliminated]}.")
                        game_state['alive'][eliminated] = False
                    else:
                        st.session_state.int_logs.append("⚠️ Voting resulted in a tie! No one was eliminated.")
                        
                    # Check win conditions
                    winner = check_winner(game_state)
                    if winner:
                        st.session_state.int_phase = 'game_over'
                        st.session_state.int_winner = winner
                        
                        # Log to DB
                        duration = game_state['round'] * 12
                        match_id = log_match(winner, game_state['round'], duration)
                        
                        players_log = []
                        for name in game_state['players']:
                            players_log.append({
                                'name': name,
                                'role': game_state['roles'][name],
                                'strategy': "Human" if name == user_name else player_instances[name].strategy,
                                'status': 'Alive' if game_state['alive'][name] else 'Dead'
                            })
                        log_players(match_id, players_log)
                        
                        for voter, tgt in votes.items():
                            log_vote(match_id, game_state['round'], voter, tgt)
                    else:
                        st.session_state.int_phase = 'night'
                        
                    st.session_state.int_game_state = game_state
                    st.rerun()

            # Phase 3: Night Phase Action
            elif st.session_state.int_phase == 'night':
                st.markdown("### 🌙 Night Phase")
                st.info("The town falls asleep. Special roles wake up to perform actions...")
                
                is_user_alive = game_state['alive'][user_name]
                
                if is_user_alive:
                    if user_role == "Mafia":
                        targets = [p for p in game_state['players'] if game_state['alive'][p] and p != user_name]
                        kill_choice = st.selectbox("Select a target to eliminate:", targets)
                        if st.button("Execute Target"):
                            st.session_state.int_user_night_target = kill_choice
                            # Execute night phase
                            self_action = st.session_state.int_user_night_target
                            result = run_night_phase(game_state, player_instances, user_night_action=self_action)
                            
                            # Log Night Action
                            st.session_state.int_logs.append(f"--- Night {game_state['round']} Actions Resolved ---")
                            if result['saved']:
                                st.session_state.int_logs.append("🛡️ A murder was attempted, but the victim was protected by the Doctor!")
                            elif result['killed_player']:
                                st.session_state.int_logs.append(f"💀 {result['killed_player']} was killed during the night!")
                                
                            winner = check_winner(game_state)
                            if winner:
                                st.session_state.int_phase = 'game_over'
                                st.session_state.int_winner = winner
                                # Log to DB
                                duration = game_state['round'] * 12
                                log_match(winner, game_state['round'], duration)
                            else:
                                game_state['round'] += 1
                                st.session_state.int_phase = 'discussion'
                                # Generate discussion for next day
                                run_discussion(game_state, player_instances)
                                
                            st.rerun()
                            
                    elif user_role == "Doctor":
                        targets = [p for p in game_state['players'] if game_state['alive'][p]]
                        protect_choice = st.selectbox("Select a player to protect tonight:", targets)
                        if st.button("Provide Protection"):
                            st.session_state.int_user_night_target = protect_choice
                            result = run_night_phase(game_state, player_instances, user_night_action=protect_choice)
                            
                            st.session_state.int_logs.append(f"--- Night {game_state['round']} Actions Resolved ---")
                            if result['saved']:
                                st.session_state.int_logs.append(f"🛡️ You successfully saved {result['doctor_target']} from the Mafia attack!")
                            elif result['killed_player']:
                                st.session_state.int_logs.append(f"💀 {result['killed_player']} was killed during the night!")
                                
                            winner = check_winner(game_state)
                            if winner:
                                st.session_state.int_phase = 'game_over'
                                st.session_state.int_winner = winner
                                log_match(winner, game_state['round'], duration)
                            else:
                                game_state['round'] += 1
                                st.session_state.int_phase = 'discussion'
                                run_discussion(game_state, player_instances)
                                
                            st.rerun()

                    elif user_role == "Detective":
                        targets = [p for p in game_state['players'] if game_state['alive'][p] and p != user_name]
                        investigate_choice = st.selectbox("Select a player to investigate:", targets)
                        if st.button("Investigate Role"):
                            result = run_night_phase(game_state, player_instances, user_night_action=investigate_choice)
                            
                            # Show Detective investigation result
                            investigated_role = result['detective_result']
                            st.session_state.int_logs.append(f"--- Night {game_state['round']} Actions Resolved ---")
                            st.session_state.int_logs.append(f"🔍 Investigation Result: {investigate_choice} is a {investigated_role}!")
                            
                            if result['saved']:
                                st.session_state.int_logs.append("🛡️ A murder was attempted, but the victim was protected by the Doctor!")
                            elif result['killed_player']:
                                st.session_state.int_logs.append(f"💀 {result['killed_player']} was killed during the night!")
                                
                            winner = check_winner(game_state)
                            if winner:
                                st.session_state.int_phase = 'game_over'
                                st.session_state.int_winner = winner
                                log_match(winner, game_state['round'], duration)
                            else:
                                game_state['round'] += 1
                                st.session_state.int_phase = 'discussion'
                                run_discussion(game_state, player_instances)
                                
                            st.rerun()
                            
                    else: # Villager sleep
                        st.write("Villagers do not have night actions. Sleep tight!")
                        if st.button("Sleep through the Night"):
                            result = run_night_phase(game_state, player_instances)
                            
                            st.session_state.int_logs.append(f"--- Night {game_state['round']} Actions Resolved ---")
                            if result['saved']:
                                st.session_state.int_logs.append("🛡️ A murder was attempted, but the victim was saved by the Doctor!")
                            elif result['killed_player']:
                                st.session_state.int_logs.append(f"💀 {result['killed_player']} was killed during the night!")
                                
                            winner = check_winner(game_state)
                            if winner:
                                st.session_state.int_phase = 'game_over'
                                st.session_state.int_winner = winner
                                log_match(winner, game_state['round'], duration)
                            else:
                                game_state['round'] += 1
                                st.session_state.int_phase = 'discussion'
                                run_discussion(game_state, player_instances)
                                
                            st.rerun()
                else:
                    # User is dead, run simulation night actions
                    st.warning("You are eliminated and observe the town from the ghost realm.")
                    if st.button("Resolve Night Actions"):
                        result = run_night_phase(game_state, player_instances)
                        st.session_state.int_logs.append(f"--- Night {game_state['round']} Actions Resolved ---")
                        if result['killed_player']:
                            st.session_state.int_logs.append(f"💀 {result['killed_player']} was killed during the night!")
                        else:
                            st.session_state.int_logs.append("🛡️ No player died during the night.")
                            
                        winner = check_winner(game_state)
                        if winner:
                            st.session_state.int_phase = 'game_over'
                            st.session_state.int_winner = winner
                        else:
                            game_state['round'] += 1
                            st.session_state.int_phase = 'discussion'
                            run_discussion(game_state, player_instances)
                            
                        st.rerun()

            # Phase 4: Game Over
            elif st.session_state.int_phase == 'game_over':
                st.markdown("### 🏆 Match Over!")
                winner = st.session_state.int_winner
                
                if winner == "Town":
                    st.success("🎉 TOWN WINS! All Mafia members were successfully eliminated!")
                else:
                    st.error("💀 MAFIA WINS! The Mafia successfully overran the townspeople!")
                    
                st.markdown("#### Final Player Roles & Strategies:")
                for p, r in game_state['roles'].items():
                    strat = "Human" if p == user_name else player_instances[p].strategy
                    st.write(f"• **{p}**: Role = {r} | AI Strategy = {strat}")
                    
                if st.button("Play New Game"):
                    st.session_state.int_game_started = False
                    st.session_state.int_phase = 'setup'
                    st.rerun()

        # Sidebar Stats / Belief Meter
        with col_right:
            st.markdown("### 📈 Live Log History")
            for log in reversed(st.session_state.int_logs):
                st.write(log)
                
            st.markdown("---")
            st.markdown("### 🔮 Bayesian AI Beliefs")
            st.markdown("Here are the real-time beliefs maintained by a **Bayesian AI** player (if alive) of who is the **Mafia**:")
            
            # Find an alive Bayesian AI player to query its beliefs
            bayesian_p = next((name for name, instance in player_instances.items() 
                               if isinstance(instance, BayesianAI) and game_state['alive'][name]), None)
            
            if bayesian_p:
                bayesian_instance = player_instances[bayesian_p]
                beliefs = bayesian_instance.get_beliefs(game_state)
                
                # Render progress bars for beliefs
                for p, prob in beliefs.items():
                    # Color bar based on suspect level
                    color = "red" if prob > 0.5 else "orange" if prob > 0.2 else "green"
                    st.markdown(f"**{p}** (P(Mafia) = {prob:.1%})")
                    st.progress(float(prob))
            else:
                st.write("No alive Bayesian AI player in this lobby to log beliefs.")

# ----------------- PAGE 3: AI SIMULATION -----------------
elif page == "AI Simulation":
    st.title("🤖 AI Simulation Laboratory")
    st.markdown("Watch 6 AI players with varying behaviors debate, vote, and calculate beliefs.")
    
    # Initialize Simulation State
    if 'sim_started' not in st.session_state:
        st.session_state.sim_started = False
        st.session_state.sim_game_state = None
        st.session_state.sim_player_instances = {}
        st.session_state.sim_logs = []
        st.session_state.sim_history_df = pd.DataFrame(columns=['Round'])
        st.session_state.sim_round = 0
        st.session_state.sim_step = 'discussion'  # discussion, voting, night, resolved
        st.session_state.sim_winner = None
        st.session_state.sim_speed = 0.5

    if not st.session_state.sim_started:
        st.subheader("Configure Simulation Parameters")
        
        # Select strategies for 6 AIs
        players = ["Arthur", "Beatrice", "Charles", "Diana", "Ethan", "Fiona"]
        
        cols = st.columns(6)
        strategies = {}
        for idx, p in enumerate(players):
            with cols[idx]:
                strategies[p] = st.selectbox(
                    f"Strategy for {p}:",
                    ["Bayesian", "Random", "Aggressive", "Defensive"],
                    index=0 if idx < 3 else (1 if idx == 3 else idx-2) # Assign a mix
                )
                
        if st.button("Initialize Simulator"):
            game_state, player_instances = initialize_game(players, strategies)
            
            # Set initial history frame
            initial_row = {'Round': 0}
            for p in players:
                initial_row[p] = 0.0 # start
                
            st.session_state.sim_game_state = game_state
            st.session_state.sim_player_instances = player_instances
            st.session_state.sim_started = True
            st.session_state.sim_logs = ["Simulator initialized. All players assigned secret roles."]
            st.session_state.sim_round = 1
            st.session_state.sim_step = 'discussion'
            st.session_state.sim_history_df = pd.DataFrame([initial_row])
            st.session_state.sim_winner = None
            st.rerun()
            
    else:
        # Load state
        game_state = st.session_state.sim_game_state
        player_instances = st.session_state.sim_player_instances
        history_df = st.session_state.sim_history_df
        
        # Control Buttons
        col_c1, col_c2, col_c3 = st.columns([2, 2, 8])
        
        # Check winner before next step
        winner = check_winner(game_state)
        
        with col_c1:
            if winner:
                st.session_state.sim_winner = winner
                st.session_state.sim_step = 'resolved'
                st.button("Simulation Done", disabled=True)
            elif st.session_state.sim_step == 'discussion':
                if st.button("Run Discussion 💬"):
                    signals = run_discussion(game_state, player_instances)
                    # Feed beliefs into Bayesian history
                    # Let's find a Bayesian AI to query
                    bayesian_p = next((name for name, instance in player_instances.items() 
                                       if isinstance(instance, BayesianAI)), None)
                    if bayesian_p:
                        # Force updates
                        beliefs = player_instances[bayesian_p].update_beliefs(game_state, current_signals=signals)
                        new_row = {'Round': game_state['round']}
                        for p in game_state['players']:
                            new_row[p] = beliefs.get(p, 0.0) if p != bayesian_p else 0.0
                        st.session_state.sim_history_df = pd.concat([history_df, pd.DataFrame([new_row])], ignore_index=True)
                        
                    st.session_state.sim_logs.append(f"--- Round {game_state['round']} Discussion ---")
                    for sig in signals:
                        st.session_state.sim_logs.append(f"{sig['sender']}: \"{sig['text']}\"")
                        
                    st.session_state.sim_step = 'voting'
                    st.rerun()
            elif st.session_state.sim_step == 'voting':
                if st.button("Run Day Vote 🗳️"):
                    votes, eliminated, is_tie = run_voting(game_state, player_instances)
                    
                    st.session_state.sim_logs.append(f"--- Round {game_state['round']} Votes ---")
                    for voter, target in votes.items():
                        st.session_state.sim_logs.append(f"• {voter} voted for {target}")
                        
                    if eliminated:
                        st.session_state.sim_logs.append(f"❌ {eliminated} was voted out! (Revealed: {game_state['roles'][eliminated]})")
                        game_state['alive'][eliminated] = False
                    else:
                        st.session_state.sim_logs.append("⚠️ Tie vote. No elimination.")
                        
                    # Check winner
                    winner = check_winner(game_state)
                    if winner:
                        st.session_state.sim_winner = winner
                        st.session_state.sim_step = 'resolved'
                    else:
                        st.session_state.sim_step = 'night'
                        
                    st.rerun()
            elif st.session_state.sim_step == 'night':
                if st.button("Run Night Action 🌙"):
                    result = run_night_phase(game_state, player_instances)
                    st.session_state.sim_logs.append(f"--- Night {game_state['round']} ---")
                    if result['saved']:
                        st.session_state.sim_logs.append("🛡️ Doctor successfully protected the target! No one died.")
                    elif result['killed_player']:
                        st.session_state.sim_logs.append(f"💀 {result['killed_player']} was eliminated at night!")
                        
                    winner = check_winner(game_state)
                    if winner:
                        st.session_state.sim_winner = winner
                        st.session_state.sim_step = 'resolved'
                    else:
                        game_state['round'] += 1
                        st.session_state.sim_step = 'discussion'
                        
                    st.rerun()
                    
        with col_c2:
            if st.button("Reset Simulator 🔄"):
                st.session_state.sim_started = False
                st.rerun()
                
        # Main visual display
        col_l, col_r = st.columns([7, 5])
        
        with col_l:
            st.subheader(f"Simulation Round {game_state['round']} - Phase: {st.session_state.sim_step.upper()}")
            
            # Displays cards
            cards = st.columns(6)
            for idx, p in enumerate(game_state['players']):
                with cards[idx]:
                    is_alive = game_state['alive'][p]
                    role = game_state['roles'][p]
                    strat = player_instances[p].strategy
                    status_class = "alive" if is_alive else "dead"
                    st.markdown(f"""
                    <div class="player-card {status_class}">
                        <h4 style="margin: 0; color: white;">{p}</h4>
                        <p style="margin: 5px 0 0 0; font-size: 11px; color: #a2a7b8;">
                            Role: <b>{role}</b><br>
                            Strategy: <i>{strat}</i><br>
                            Status: {'🟢 Alive' if is_alive else '🔴 Dead'}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Simulation Logs
            st.markdown("### 📋 Game Events Log")
            st.markdown("<div class='chat-container' style='height: 350px;'>", unsafe_allow_html=True)
            for log in reversed(st.session_state.sim_logs):
                st.write(log)
            st.markdown("</div>", unsafe_allow_html=True)
            
            if st.session_state.sim_winner:
                winner = st.session_state.sim_winner
                if winner == "Town":
                    st.success("🎉 TOWN WINS! Mafia has been eliminated!")
                else:
                    st.error("💀 MAFIA WINS! Townspeople were overrun!")
                    
        with col_r:
            st.subheader("📊 Live Belief Chart")
            if len(history_df) > 1:
                # Plot trajectory
                fig = plot_belief_trajectory(history_df)
                st.pyplot(fig)
            else:
                st.info("Chart will populate once round 1 discussion has run.")
                
            st.markdown("---")
            # Display current beliefs
            bayesian_p = next((name for name, instance in player_instances.items() 
                               if isinstance(instance, BayesianAI)), None)
            if bayesian_p:
                st.markdown(f"**Bayesian AI Suspect Tracker ({bayesian_p}'s Perspective)**")
                for p, prob in player_instances[bayesian_p].get_beliefs(game_state).items():
                    if p != bayesian_p:
                        st.markdown(f"{p}: P(Mafia) = {prob:.1%}")
                        st.progress(float(prob))

# ----------------- PAGE 4: STATISTICS DASHBOARD -----------------
elif page == "Statistics Dashboard":
    st.title("📊 Statistics Dashboard")
    st.markdown("Analyze historical game performances, win rates, and AI strategies stored in SQLite.")
    
    # Reload button
    if st.button("Force Reload Data"):
        st.rerun()
        
    df_recent = get_recent_matches()
    
    if df_recent.empty:
        st.warning("No matches logged in the database yet. Play a game or run simulations to view charts.")
    else:
        # Metrics row
        conn = sqlite3.connect(DB_PATH)
        total_games = conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
        mafia_wins = conn.execute("SELECT COUNT(*) FROM matches WHERE winner = 'Mafia'").fetchone()[0]
        town_wins = conn.execute("SELECT COUNT(*) FROM matches WHERE winner = 'Town'").fetchone()[0]
        avg_rounds = conn.execute("SELECT AVG(rounds) FROM matches").fetchone()[0]
        conn.close()
        
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        with m_col1:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div class="chat-sender">TOTAL MATCHES</div>
                <div class="metric-value" style="color: #636EFA;">{total_games}</div>
            </div>
            """, unsafe_allow_html=True)
        with m_col2:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div class="chat-sender">TOWN WINS</div>
                <div class="metric-value">{town_wins} ({town_wins/total_games*100:.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        with m_col3:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div class="chat-sender">MAFIA WINS</div>
                <div class="metric-value" style="color: #EF553B;">{mafia_wins} ({mafia_wins/total_games*100:.1f}%)</div>
            </div>
            """, unsafe_allow_html=True)
        with m_col4:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div class="chat-sender">AVG. ROUNDS</div>
                <div class="metric-value" style="color: #AB63FA;">{avg_rounds:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            
        # Charts Row
        col1, col2 = st.columns(2)
        with col1:
            fig_win = get_win_rates_plot()
            st.pyplot(fig_win)
            
        with col2:
            fig_rounds = get_match_lengths_plot()
            st.pyplot(fig_rounds)
            
        st.markdown("### 🏆 AI Strategy Win Rates")
        fig_strats = get_strategy_win_rates_plot()
        st.pyplot(fig_strats)
        
        # Recent matches table
        st.markdown("### 🕒 Recent Match Log")
        st.dataframe(df_recent, use_container_width=True)
