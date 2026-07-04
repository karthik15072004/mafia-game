def run_night_phase(game_state, player_instances, user_night_action=None):
    """
    Executes the night actions:
    - Mafia chooses target to kill.
    - Doctor chooses target to protect.
    - Detective chooses target to investigate.
    
    user_night_action: target player name chosen by the human player.
    Returns: dict with summary of the night actions.
    """
    alive = [p for p, alive in game_state['alive'].items() if alive]
    
    mafia_target = None
    doctor_target = None
    detective_target = None
    
    # 1. Mafia Action
    mafia_player = next((p for p, r in game_state['roles'].items() if r == "Mafia"), None)
    if mafia_player and mafia_player in alive:
        if mafia_player == game_state.get('user_player') and user_night_action is not None:
            mafia_target = user_night_action
        else:
            mafia_target = player_instances[mafia_player].choose_night_action(game_state)
            
    # 2. Doctor Action
    doctor_player = next((p for p, r in game_state['roles'].items() if r == "Doctor"), None)
    if doctor_player and doctor_player in alive:
        if doctor_player == game_state.get('user_player') and user_night_action is not None:
            doctor_target = user_night_action
        else:
            doctor_target = player_instances[doctor_player].choose_night_action(game_state)

    # 3. Detective Action
    detective_player = next((p for p, r in game_state['roles'].items() if r == "Detective"), None)
    detective_result = None
    if detective_player and detective_player in alive:
        if detective_player == game_state.get('user_player') and user_night_action is not None:
            detective_target = user_night_action
        else:
            detective_target = player_instances[detective_player].choose_night_action(game_state)
            
        if detective_target:
            detective_result = game_state['roles'][detective_target]
            # Store in game state investigations for Detective AI to consume
            if 'investigations' not in game_state:
                game_state['investigations'] = {}
            game_state['investigations'][detective_target] = detective_result

    # Resolve night actions
    killed_player = None
    saved = False
    
    if mafia_target:
        if mafia_target == doctor_target:
            saved = True
        else:
            killed_player = mafia_target
            game_state['alive'][killed_player] = False
            
    return {
        "mafia_target": mafia_target,
        "doctor_target": doctor_target,
        "detective_target": detective_target,
        "detective_result": detective_result,
        "killed_player": killed_player,
        "saved": saved
    }
