from game.voting_system import determine_eliminated

def run_discussion(game_state, player_instances):
    """
    Executes the discussion round where all alive players generate signaling statements.
    Incremental update of current_signals so later players can react to earlier ones.
    """
    game_state['current_signals'] = []
    
    # We shuffle discussion order slightly to prevent turn bias, but keep it sequential
    alive_players = [p for p, alive in game_state['alive'].items() if alive]
    
    for player_name in alive_players:
        if player_name in player_instances:
            ai_instance = player_instances[player_name]
            # Generate signal
            signal = ai_instance.generate_discussion_message(game_state)
            game_state['current_signals'].append(signal)
            
            # If there are Bayesian players, they update beliefs based on the new signal
            # (Done dynamically inside their methods when called, but this populates the signal list)
            
    return game_state['current_signals']

def run_voting(game_state, player_instances, user_vote=None):
    """
    Collects votes from all alive players.
    user_vote: if human is playing, their selected target name.
    """
    votes = {}
    game_state['current_votes_partial'] = votes  # Let defensive players see partial votes if needed
    
    alive_players = [p for p, alive in game_state['alive'].items() if alive]
    
    for player_name in alive_players:
        if player_name == game_state.get('user_player') and user_vote is not None:
            votes[player_name] = user_vote
        else:
            if player_name in player_instances:
                ai_instance = player_instances[player_name]
                vote = ai_instance.choose_vote(game_state)
                votes[player_name] = vote
                
    eliminated, counts, is_tie = determine_eliminated(votes)
    
    # Clean up temporary state
    if 'current_votes_partial' in game_state:
        del game_state['current_votes_partial']
        
    return votes, eliminated, is_tie
