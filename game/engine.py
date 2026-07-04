import random
from game.role_assignment import assign_roles
from game.day_phase import run_discussion, run_voting
from game.night_phase import run_night_phase
from ai.random_ai import RandomAI
from ai.aggressive_ai import AggressiveAI
from ai.defensive_ai import DefensiveAI
from ai.bayesian_ai import BayesianAI
from database.db import log_match, log_players, log_vote

def check_winner(game_state):
    """
    Checks if a winning condition is met.
    Returns: 'Town', 'Mafia', or None (if game continues).
    """
    alive_roles = [role for p, role in game_state['roles'].items() if game_state['alive'][p]]
    mafia_count = alive_roles.count("Mafia")
    town_count = len(alive_roles) - mafia_count
    
    if mafia_count == 0:
        return "Town"
    elif mafia_count >= town_count:
        return "Mafia"
    return None

def create_ai_player(name, role, strategy):
    """Instantiates the correct AI class based on strategy name."""
    if strategy == "Random":
        return RandomAI(name, role, strategy)
    elif strategy == "Aggressive":
        return AggressiveAI(name, role, strategy)
    elif strategy == "Defensive":
        return DefensiveAI(name, role, strategy)
    elif strategy == "Bayesian":
        return BayesianAI(name, role, strategy)
    else:
        # Fallback to RandomAI (or a placeholder for Human)
        return RandomAI(name, role, strategy)

def initialize_game(player_names, strategies, user_player=None):
    """
    Initializes a new game state.
    player_names: list of 6 strings
    strategies: dict of {player_name: strategy_name}
    user_player: name of the human player if any
    """
    roles = assign_roles(player_names)
    alive = {name: True for name in player_names}
    
    game_state = {
        'players': player_names,
        'roles': roles,
        'alive': alive,
        'history': [],
        'user_player': user_player,
        'investigations': {},  # Share Detective discoveries privately
        'current_signals': [],
        'round': 1
    }
    
    # Instantiate AIs
    player_instances = {}
    for name in player_names:
        if name != user_player:
            player_instances[name] = create_ai_player(name, roles[name], strategies[name])
            
    # If Bayesian AI is in the game, initialize its beliefs
    for name, instance in player_instances.items():
        if isinstance(instance, BayesianAI):
            instance.initialize_beliefs(game_state)
            
    return game_state, player_instances

def run_full_simulation_game(player_names, strategies):
    """
    Runs a full AI-vs-AI simulation game, logs the outcome in the DB, and returns match summary.
    """
    game_state, player_instances = initialize_game(player_names, strategies)
    
    round_num = 1
    votes_history = []
    
    while True:
        # Check winner before day
        winner = check_winner(game_state)
        if winner:
            break
            
        # 1. Day Phase (Discussion & Voting)
        signals = run_discussion(game_state, player_instances)
        votes, eliminated, is_tie = run_voting(game_state, player_instances)
        
        # Save votes history for DB logging later
        for voter, target in votes.items():
            if target:
                votes_history.append((round_num, voter, target))
                
        round_summary = {
            'round': round_num,
            'signals': signals,
            'votes': votes,
            'eliminated': eliminated,
            'is_tie': is_tie,
            'night': None
        }
        
        if eliminated:
            game_state['alive'][eliminated] = False
            
        # Check winner after vote
        winner = check_winner(game_state)
        if winner:
            game_state['history'].append(round_summary)
            break
            
        # 2. Night Phase
        night_result = run_night_phase(game_state, player_instances)
        round_summary['night'] = night_result
        
        game_state['history'].append(round_summary)
        
        # Check winner after night kills
        winner = check_winner(game_state)
        if winner:
            break
            
        if round_num >= 15:
            winner = "Mafia"
            break
        round_num += 1
        game_state['round'] = round_num

    # Game Over - log results in Database
    duration = round_num * 10  # simulated seconds
    match_id = log_match(winner, round_num, duration)
    
    players_log = []
    for name in player_names:
        players_log.append({
            'name': name,
            'role': game_state['roles'][name],
            'strategy': strategies[name],
            'status': 'Alive' if game_state['alive'][name] else 'Dead'
        })
    log_players(match_id, players_log)
    
    for r_num, voter, target in votes_history:
        log_vote(match_id, r_num, voter, target)
        
    return {
        'match_id': match_id,
        'winner': winner,
        'rounds': round_num,
        'roles': game_state['roles']
    }
