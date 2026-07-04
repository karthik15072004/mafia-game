import random

class AIBase:
    def __init__(self, name, role, strategy):
        self.name = name
        self.role = role
        self.strategy = strategy
        # Initial belief: each player knows their own role
        # Mafia knows they are the only Mafia, so they know all others are Town.
        self.known_roles = {self.name: self.role}
        if self.role == "Mafia":
            # Mafia knows everyone else is not Mafia (since there is only 1 Mafia)
            pass

    def get_alive_players(self, game_state):
        """Returns list of players who are alive."""
        return [p for p, alive in game_state['alive'].items() if alive]

    def get_suspects(self, game_state):
        """Returns list of alive players other than self."""
        alive = self.get_alive_players(game_state)
        return [p for p in alive if p != self.name]

    def choose_vote(self, game_state):
        """Must return a player name to vote for, or None."""
        raise NotImplementedError

    def choose_night_action(self, game_state):
        """
        Mafia: return player name to kill.
        Doctor: return player name to protect.
        Detective: return player name to investigate.
        Villager: return None.
        """
        raise NotImplementedError

    def generate_discussion_message(self, game_state):
        """Returns a dict representing a signal: {'sender': self.name, 'type': signal_type, 'target': target, 'text': text}"""
        raise NotImplementedError
