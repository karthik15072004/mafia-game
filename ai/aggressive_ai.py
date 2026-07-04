import random
from ai.ai_base import AIBase

class AggressiveAI(AIBase):
    def __init__(self, name, role, strategy):
        super().__init__(name, role, strategy)
        self.grudges = {}  # Tracks how many times someone voted for/accused this player

    def update_grudges(self, game_state):
        # Scan voting history of the last round (if exists)
        if game_state['history']:
            last_round = game_state['history'][-1]
            # Check votes
            last_votes = last_round.get('votes', {})
            for voter, target in last_votes.items():
                if target == self.name:
                    self.grudges[voter] = self.grudges.get(voter, 0) + 2  # High grudge for votes
            
            # Check signals
            last_signals = last_round.get('signals', [])
            for sig in last_signals:
                if sig['type'] == "ACCUSE" and sig['target'] == self.name:
                    self.grudges[sig['sender']] = self.grudges.get(sig['sender'], 0) + 1  # Medium grudge for accusations

    def get_top_grudge(self, game_state):
        self.update_grudges(game_state)
        suspects = self.get_suspects(game_state)
        # Filter grudges to only alive players
        active_grudges = {p: self.grudges[p] for p in suspects if p in self.grudges}
        if active_grudges:
            # Return player with maximum grudge
            return max(active_grudges, key=active_grudges.get)
        return None

    def choose_vote(self, game_state):
        target = self.get_top_grudge(game_state)
        if target:
            return target
        
        # If no grudges, vote for the player who has the most accusations in the current round
        current_signals = game_state.get('current_signals', [])
        accusation_counts = {}
        for sig in current_signals:
            if sig['type'] == "ACCUSE" and sig['target'] in self.get_suspects(game_state):
                accusation_counts[sig['target']] = accusation_counts.get(sig['target'], 0) + 1
        
        if accusation_counts:
            return max(accusation_counts, key=accusation_counts.get)
            
        # Fallback to random suspect
        suspects = self.get_suspects(game_state)
        return random.choice(suspects) if suspects else None

    def choose_night_action(self, game_state):
        alive = self.get_alive_players(game_state)
        suspects = self.get_suspects(game_state)
        
        if self.role == "Mafia":
            # Kill top grudge or random suspect
            target = self.get_top_grudge(game_state)
            if target and target in suspects:
                return target
            return random.choice(suspects) if suspects else None
        elif self.role == "Doctor":
            # Protect self or random alive
            return self.name if self.name in alive else (random.choice(alive) if alive else None)
        elif self.role == "Detective":
            # Investigate top grudge or random suspect
            target = self.get_top_grudge(game_state)
            if target and target in suspects:
                return target
            return random.choice(suspects) if suspects else None
        return None

    def generate_discussion_message(self, game_state):
        target = self.get_top_grudge(game_state)
        if target:
            text = f"I am going after {target}! They are clearly trying to get rid of me!"
            return {
                "sender": self.name,
                "type": "ACCUSE",
                "target": target,
                "text": text
            }
        
        suspects = self.get_suspects(game_state)
        if suspects:
            target = random.choice(suspects)
            text = f"I'm attacking {target}! They've been too quiet."
            return {
                "sender": self.name,
                "type": "ACCUSE",
                "target": target,
                "text": text
            }
            
        return {
            "sender": self.name,
            "type": "CLAIM_VILLAGER",
            "target": None,
            "text": "I will tear down whoever the Mafia is!"
        }
