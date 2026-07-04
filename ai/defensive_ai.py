import random
from ai.ai_base import AIBase

class DefensiveAI(AIBase):
    def get_my_accusers(self, game_state):
        accusers = set()
        # Check current signals
        current_signals = game_state.get('current_signals', [])
        for sig in current_signals:
            if sig['type'] == "ACCUSE" and sig['target'] == self.name:
                accusers.add(sig['sender'])
        # Check last round's votes
        if game_state['history']:
            last_round = game_state['history'][-1]
            last_votes = last_round.get('votes', {})
            for voter, target in last_votes.items():
                if target == self.name:
                    accusers.add(voter)
        return [p for p in accusers if p in self.get_suspects(game_state)]

    def choose_vote(self, game_state):
        # If accused/voted by someone, vote for them to defend self
        accusers = self.get_my_accusers(game_state)
        if accusers:
            return random.choice(accusers)
            
        # Otherwise, try to vote with the majority (consensus) to blend in
        current_votes = game_state.get('current_votes_partial', {})  # partial votes cast so far
        vote_counts = {}
        for voter, target in current_votes.items():
            if target and target != self.name:
                vote_counts[target] = vote_counts.get(target, 0) + 1
                
        suspects = self.get_suspects(game_state)
        valid_targets = [t for t in vote_counts if t in suspects]
        if valid_targets:
            # Join the consensus
            return max(valid_targets, key=vote_counts.get)
            
        # Fallback to random suspect
        return random.choice(suspects) if suspects else None

    def choose_night_action(self, game_state):
        alive = self.get_alive_players(game_state)
        suspects = self.get_suspects(game_state)
        
        if self.role == "Mafia":
            # Target active accusers or random
            accusers = self.get_my_accusers(game_state)
            if accusers:
                return random.choice(accusers)
            return random.choice(suspects) if suspects else None
        elif self.role == "Doctor":
            # Prioritize self-protection!
            return self.name if self.name in alive else (random.choice(alive) if alive else None)
        elif self.role == "Detective":
            # Investigate accusers to see if they are Mafia
            accusers = self.get_my_accusers(game_state)
            if accusers:
                return random.choice(accusers)
            return random.choice(suspects) if suspects else None
        return None

    def generate_discussion_message(self, game_state):
        accusers = self.get_my_accusers(game_state)
        if accusers:
            # If I am doctor or detective, and under threat, claim role!
            if self.role in ["Doctor", "Detective"]:
                text = f"Wait! Do not vote for me! I am actually the {self.role}!"
                return {
                    "sender": self.name,
                    "type": f"CLAIM_{self.role.upper()}",
                    "target": None,
                    "text": text
                }
            else:
                target = random.choice(accusers)
                text = f"I am a innocent Villager. {target} is accusing me to deflect suspicion!"
                return {
                    "sender": self.name,
                    "type": "ACCUSE",
                    "target": target,
                    "text": text
                }
        
        # Otherwise, write a defensive claim or defend someone else
        text = "I am focusing on survival. Let's make a careful decision."
        return {
            "sender": self.name,
            "type": "CLAIM_VILLAGER",
            "target": None,
            "text": text
        }
