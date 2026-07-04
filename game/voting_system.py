def count_votes(votes):
    """
    Counts votes cast by players.
    votes: dict of {voter: target}
    Returns: dict of {target: count} sorted descending.
    """
    counts = {}
    for target in votes.values():
        if target:
            counts[target] = counts.get(target, 0) + 1
    return counts

def determine_eliminated(votes):
    """
    Given votes, determines who is eliminated.
    If there is a tie for the most votes, no one is eliminated (standard tie-breaker).
    Returns: (eliminated_player_name_or_None, vote_counts_dict, is_tie_boolean)
    """
    counts = count_votes(votes)
    if not counts:
        return None, {}, False
    
    max_votes = max(counts.values())
    candidates = [player for player, count in counts.items() if count == max_votes]
    
    if len(candidates) > 1:
        # It's a tie, no one is eliminated
        return None, counts, True
    
    return candidates[0], counts, False
