import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from database.db import DB_PATH

def set_chart_style():
    """Sets a premium dark styling for Matplotlib charts."""
    plt.style.use('dark_background')
    plt.rcParams['figure.facecolor'] = '#1a1c24'
    plt.rcParams['axes.facecolor'] = '#1a1c24'
    plt.rcParams['axes.edgecolor'] = '#2d313f'
    plt.rcParams['grid.color'] = '#2d313f'
    plt.rcParams['font.size'] = 10
    plt.rcParams['xtick.color'] = '#a2a7b8'
    plt.rcParams['ytick.color'] = '#a2a7b8'
    plt.rcParams['axes.labelcolor'] = '#a2a7b8'
    plt.rcParams['text.color'] = '#ffffff'

def get_win_rates_plot():
    """Generates a pie chart of Mafia vs Town win rates."""
    set_chart_style()
    conn = sqlite3.connect(DB_PATH)
    
    query = "SELECT winner, COUNT(*) as count FROM matches GROUP BY winner"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    fig, ax = plt.subplots(figsize=(6, 4))
    
    if df.empty:
        ax.text(0.5, 0.5, "No Match Data Available Yet", ha='center', va='center')
        ax.axis('off')
        return fig
        
    colors = ['#EF553B' if w == 'Mafia' else '#636EFA' for w in df['winner']]
    
    wedges, texts, autotexts = ax.pie(
        df['count'], 
        labels=df['winner'], 
        autopct='%1.1f%%',
        startangle=90, 
        colors=colors,
        wedgeprops={'edgecolor': '#1a1c24', 'linewidth': 2, 'antialiased': True}
    )
    
    for text in texts:
        text.set_color('#ffffff')
    for autotext in autotexts:
        autotext.set_color('#ffffff')
        autotext.set_weight('bold')
        
    ax.set_title("Win Rates (Mafia vs Town)", pad=20, fontsize=12, color='#ffffff', weight='bold')
    fig.tight_layout()
    return fig

def get_strategy_win_rates_plot():
    """Generates a bar chart showing the win rates of different AI strategies."""
    set_chart_style()
    conn = sqlite3.connect(DB_PATH)
    
    query = """
        SELECT 
            p.strategy,
            COUNT(*) as total_played,
            SUM(CASE WHEN (p.role = 'Mafia' AND m.winner = 'Mafia') OR (p.role != 'Mafia' AND m.winner = 'Town') THEN 1 ELSE 0 END) as total_wins
        FROM players p
        JOIN matches m ON p.match_id = m.match_id
        GROUP BY p.strategy
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    fig, ax = plt.subplots(figsize=(8, 4))
    
    if df.empty:
        ax.text(0.5, 0.5, "No Match Data Available Yet", ha='center', va='center')
        ax.axis('off')
        return fig
        
    df['win_rate'] = (df['total_wins'] / df['total_played']) * 100
    df = df.sort_values(by='win_rate', ascending=False)
    
    # Elegant custom colors for strategies
    strategy_colors = {
        'Random': '#7f7f7f',
        'Aggressive': '#d62728',
        'Defensive': '#2ca02c',
        'Bayesian': '#1f77b4',
        'Human': '#bcbd22'
    }
    
    colors = [strategy_colors.get(s, '#17becf') for s in df['strategy']]
    
    bars = ax.bar(df['strategy'], df['win_rate'], color=colors, width=0.5, edgecolor='#2d313f')
    
    # Add values on top of bars
    for bar in bars:
        yval = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width()/2.0, 
            yval + 2, 
            f"{yval:.1f}%", 
            ha='center', 
            va='bottom', 
            weight='bold', 
            color='#ffffff'
        )
        
    ax.set_ylabel("Win Rate (%)", fontsize=10, labelpad=10)
    ax.set_title("AI Strategy Win Rates", pad=20, fontsize=12, color='#ffffff', weight='bold')
    ax.set_ylim(0, 110)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    
    # Remove top and right borders
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    fig.tight_layout()
    return fig

def get_match_lengths_plot():
    """Generates a histogram of match lengths (number of rounds)."""
    set_chart_style()
    conn = sqlite3.connect(DB_PATH)
    
    query = "SELECT rounds FROM matches"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    fig, ax = plt.subplots(figsize=(6, 4))
    
    if df.empty:
        ax.text(0.5, 0.5, "No Match Data Available Yet", ha='center', va='center')
        ax.axis('off')
        return fig
        
    rounds = df['rounds']
    bins = np.arange(1, max(rounds) + 2) - 0.5
    
    ax.hist(rounds, bins=bins, color='#ab63fa', rwidth=0.8, edgecolor='#2d313f')
    ax.set_xticks(range(1, max(rounds) + 1))
    ax.set_xlabel("Rounds Played", labelpad=10)
    ax.set_ylabel("Match Count", labelpad=10)
    ax.set_title("Match Lengths (Rounds to Game Over)", pad=20, fontsize=12, color='#ffffff', weight='bold')
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    fig.tight_layout()
    return fig

def plot_belief_trajectory(history_df):
    """
    Plots the probability of each player being the Mafia over time.
    history_df has columns: 'Round', 'P1_Prob', 'P2_Prob', ...
    """
    set_chart_style()
    
    fig, ax = plt.subplots(figsize=(8, 4.5))
    
    # Exclude 'Round' column for plotting
    players = [col for col in history_df.columns if col != 'Round']
    
    # Harmonious colors for player lines
    color_cycle = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
    
    for i, player in enumerate(players):
        ax.plot(
            history_df['Round'], 
            history_df[player], 
            marker='o', 
            linewidth=2, 
            label=player, 
            color=color_cycle[i % len(color_cycle)]
        )
        
    ax.set_xlabel("Round (Game Turn)", labelpad=10)
    ax.set_ylabel("Probability of Being Mafia", labelpad=10)
    ax.set_ylim(-0.05, 1.05)
    ax.set_title("Bayesian Belief Trajectory", pad=20, fontsize=12, color='#ffffff', weight='bold')
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', frameon=True, facecolor='#252836', edgecolor='#2d313f')
    ax.grid(True, linestyle='--', alpha=0.2)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    fig.tight_layout()
    return fig
