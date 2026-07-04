import random

ROLES = ["Mafia", "Villager", "Villager", "Doctor", "Detective", "Villager"]

def assign_roles(player_names):
    """
    Shuffles and assigns roles to the given list of player names.
    player_names: list of 6 strings.
    Returns: dict mapping player name to their role.
    """
    assert len(player_names) == 6, "Mafia requires exactly 6 players"
    shuffled_roles = list(ROLES)
    random.shuffle(shuffled_roles)
    return {name: role for name, role in zip(player_names, shuffled_roles)}
