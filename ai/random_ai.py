import random
from ai.ai_base import AIBase

class RandomAI(AIBase):
    def choose_vote(self, game_state):
        suspects = self.get_suspects(game_state)
        return random.choice(suspects) if suspects else None

    def choose_night_action(self, game_state):
        alive = self.get_alive_players(game_state)
        suspects = self.get_suspects(game_state)
        
        if self.role == "Mafia":
            # Kill a suspect
            return random.choice(suspects) if suspects else None
        elif self.role == "Doctor":
            # Protect anyone alive (including self)
            return random.choice(alive) if alive else None
        elif self.role == "Detective":
            # Investigate a suspect
            return random.choice(suspects) if suspects else None
        return None

    def generate_discussion_message(self, game_state):
        suspects = self.get_suspects(game_state)
        signal_type = random.choice(["CLAIM_VILLAGER", "ACCUSE", "DEFEND"])
        
        target = None
        text = ""
        
        if signal_type == "ACCUSE" and suspects:
            target = random.choice(suspects)
            text = f"I suspect {target} is Mafia."
        elif signal_type == "DEFEND" and suspects:
            target = random.choice(suspects)
            text = f"I think {target} is innocent."
        else:
            signal_type = "CLAIM_VILLAGER"
            text = "I am a regular Villager and I want to find the Mafia."
            
        return {
            "sender": self.name,
            "type": signal_type,
            "target": target,
            "text": text
        }
