import random
from ai.ai_base import AIBase

class BayesianAI(AIBase):
    def __init__(self, name, role, strategy):
        super().__init__(name, role, strategy)
        self.beliefs = {}  # P(Player = Mafia)
        self.confirmed_town = set()
        self.confirmed_mafia = None

    def initialize_beliefs(self, game_state):
        """Initializes beliefs on round 1."""
        alive_suspects = [p for p in game_state['players'] if p != self.name]
        
        if self.role == "Mafia":
            # Mafia has complete information: everyone else is Town
            for p in alive_suspects:
                self.beliefs[p] = 0.0
            self.confirmed_town.update(alive_suspects)
        else:
            # Prior: 1 Mafia among 5 other players = 0.20
            prior = 1.0 / len(alive_suspects) if alive_suspects else 0.0
            for p in alive_suspects:
                self.beliefs[p] = prior

    def get_beliefs(self, game_state):
        """Returns the current belief dict, initializing if empty."""
        if not self.beliefs:
            self.initialize_beliefs(game_state)
        
        # Sync with dead players
        for p, alive in game_state['alive'].items():
            if not alive:
                self.beliefs[p] = 0.0
                if p == self.confirmed_mafia:
                    self.confirmed_mafia = None
                self.confirmed_town.discard(p)
                
        # If Mafia was revealed dead, all remaining alive players are Town
        # Note: True roles of dead players are revealed at end of round
        return self.beliefs

    def update_beliefs(self, game_state, current_signals=None):
        """Updates beliefs using Bayes' Rule based on actions and signals."""
        self.get_beliefs(game_state)
        
        # 1. Process Detective investigations if self is Detective
        if self.role == "Detective" and 'investigations' in game_state:
            for target, role in game_state['investigations'].items():
                if role == "Mafia":
                    self.confirmed_mafia = target
                    self.beliefs[target] = 1.0
                    for p in self.beliefs:
                        if p != target:
                            self.beliefs[p] = 0.0
                            self.confirmed_town.add(p)
                else:
                    self.confirmed_town.add(target)
                    self.beliefs[target] = 0.0

        # If we already have a confirmed Mafia, other players are 0.0
        if self.confirmed_mafia:
            for p in self.beliefs:
                if p == self.confirmed_mafia:
                    self.beliefs[p] = 1.0
                else:
                    self.beliefs[p] = 0.0
            return self.beliefs

        # 2. Process signals from the current round
        signals_to_process = current_signals if current_signals is not None else game_state.get('current_signals', [])
        for sig in signals_to_process:
            sender = sig['sender']
            if sender == self.name or sender not in self.beliefs:
                continue
                
            sig_type = sig['type']
            target = sig.get('target')
            
            # Apply Bayesian update for discussion signal
            self._apply_bayesian_update(sender, sig_type, target, game_state)

        # 3. Process votes from the last round (if any)
        if game_state['history']:
            last_round = game_state['history'][-1]
            last_votes = last_round.get('votes', {})
            for voter, target in last_votes.items():
                if voter == self.name or voter not in self.beliefs:
                    continue
                # Apply Bayesian update for voting behavior
                self._apply_bayesian_update(voter, "VOTE", target, game_state)

        # 4. Normalize beliefs of remaining unknown alive players
        self._normalize_beliefs(game_state)
        return self.beliefs

    def _apply_bayesian_update(self, actor, action_type, target, game_state):
        """
        Updates P(actor = Mafia) based on action_type and target.
        Uses marginalization over target's role using our current belief of the target.
        """
        p_actor_mafia = self.beliefs[actor]
        
        # If actor is already confirmed Town, no need to update
        if actor in self.confirmed_town:
            return

        # Target belief of being Mafia
        b_target = 0.0
        if target and target in self.beliefs:
            b_target = self.beliefs[target]

        # Define Likelihoods P(Action | Actor_Role, Target_Role)
        # Form: (P(Action | Actor=Mafia, Target=Mafia), P(Action | Actor=Mafia, Target=Town),
        #        P(Action | Actor=Town, Target=Mafia), P(Action | Actor=Town, Target=Town))
        
        if action_type == "ACCUSE":
            # Mafia accusing: cannot accuse self (Target=Mafia means target is actor, which is impossible since there's 1 Mafia. Wait, Mafia can accuse Town).
            # If target is Mafia, Mafia actor cannot accuse target because there's only 1 Mafia. So P(Accuse Mafia | Mafia actor) = 0.0.
            likes = (0.0, 0.6, 0.5, 0.2)
        elif action_type == "DEFEND":
            # Mafia defending: cannot defend another Mafia (since only 1).
            likes = (0.0, 0.1, 0.1, 0.4)
        elif action_type == "CLAIM_DOCTOR":
            # Doctor claim: Mafia bluffing vs Town (mostly Doctor) claiming
            likes = (0.2, 0.2, 0.15, 0.02)  # Actor=Mafia, Actor=Town
            # For role claims, target doesn't matter, so we can ignore target.
            p_action_mafia = likes[0]
            p_action_town = likes[2]
            
            # Apply Bayes
            posterior = (p_action_mafia * p_actor_mafia) / (
                (p_action_mafia * p_actor_mafia) + (p_action_town * (1.0 - p_actor_mafia)) + 1e-9
            )
            self.beliefs[actor] = max(0.01, min(0.99, posterior))
            return
        elif action_type == "CLAIM_DETECTIVE":
            likes = (0.2, 0.2, 0.15, 0.02)
            p_action_mafia = likes[0]
            p_action_town = likes[2]
            posterior = (p_action_mafia * p_actor_mafia) / (
                (p_action_mafia * p_actor_mafia) + (p_action_town * (1.0 - p_actor_mafia)) + 1e-9
            )
            self.beliefs[actor] = max(0.01, min(0.99, posterior))
            return
        elif action_type == "VOTE":
            likes = (0.0, 0.8, 0.6, 0.3)
        else:
            return # Unknown action

        # Marginals
        p_action_mafia = likes[0] * b_target + likes[1] * (1.0 - b_target)
        p_action_town = likes[2] * b_target + likes[3] * (1.0 - b_target)

        # Apply Bayes
        denom = (p_action_mafia * p_actor_mafia) + (p_action_town * (1.0 - p_actor_mafia))
        if denom > 1e-9:
            posterior = (p_action_mafia * p_actor_mafia) / denom
            self.beliefs[actor] = max(0.01, min(0.99, posterior))

    def _normalize_beliefs(self, game_state):
        """
        Normalizes beliefs of alive players.
        Since there is exactly 1 Mafia in the game among alive players (excluding self if we know we are Town).
        """
        alive = self.get_alive_players(game_state)
        suspects = [p for p in alive if p != self.name]
        
        if not suspects:
            return
            
        # If we are Mafia, we know beliefs are all 0.0. No normalization needed.
        if self.role == "Mafia":
            for p in suspects:
                self.beliefs[p] = 0.0
            return

        # If we are Town, sum of beliefs of alive suspects must equal 1.0 (since exactly 1 Mafia is alive)
        # If we already have a confirmed Mafia, their belief is 1.0, others are 0.0.
        if self.confirmed_mafia and self.confirmed_mafia in suspects:
            for p in suspects:
                self.beliefs[p] = 1.0 if p == self.confirmed_mafia else 0.0
            return

        # Sum of current beliefs of alive suspects
        total = sum(self.beliefs.get(p, 0.2) for p in suspects)
        if total > 0:
            for p in suspects:
                self.beliefs[p] = self.beliefs.get(p, 0.2) / total
        else:
            # Fallback to uniform
            for p in suspects:
                self.beliefs[p] = 1.0 / len(suspects)

    def choose_vote(self, game_state):
        self.update_beliefs(game_state)
        suspects = self.get_suspects(game_state)
        if not suspects:
            return None
            
        # Vote for the player with the highest belief of being Mafia
        target = max(suspects, key=lambda p: self.beliefs.get(p, 0.0))
        return target

    def choose_night_action(self, game_state):
        self.update_beliefs(game_state)
        alive = self.get_alive_players(game_state)
        suspects = self.get_suspects(game_state)
        
        if self.role == "Mafia":
            # Kill the most confirmed Town player (lowest belief of Mafia)
            target = min(suspects, key=lambda p: self.beliefs.get(p, 1.0))
            return target
        elif self.role == "Doctor":
            # Protect the most confirmed Town player (excluding self, or self if suspect is high)
            # Or protect self if self is being accused
            accused_self = any(sig['type'] == "ACCUSE" and sig['target'] == self.name 
                               for sig in game_state.get('current_signals', []))
            if accused_self and self.name in alive:
                return self.name
                
            other_alive = [p for p in alive if p != self.name]
            if other_alive:
                return min(other_alive, key=lambda p: self.beliefs.get(p, 1.0))
            return self.name
        elif self.role == "Detective":
            # Investigate the player with high uncertainty (closest to 0.5, or highest belief who isn't confirmed)
            unconfirmed = [p for p in suspects if p not in self.confirmed_town and p != self.confirmed_mafia]
            if unconfirmed:
                # Investigate the one we suspect most to verify
                return max(unconfirmed, key=lambda p: self.beliefs.get(p, 0.0))
            return random.choice(suspects) if suspects else None
        return None

    def generate_discussion_message(self, game_state):
        self.update_beliefs(game_state)
        suspects = self.get_suspects(game_state)
        
        # If Detective and found Mafia: signaling!
        if self.role == "Detective" and self.confirmed_mafia and self.confirmed_mafia in suspects:
            return {
                "sender": self.name,
                "type": "CLAIM_DETECTIVE",
                "target": self.confirmed_mafia,
                "text": f"I am the Detective! I investigated {self.confirmed_mafia} and they are MAFIA! Vote them out!"
            }
            
        # If Doctor/Detective and being highly suspected (belief > 0.4 or accusations), claim!
        accused_self = any(sig['type'] == "ACCUSE" and sig['target'] == self.name 
                           for sig in game_state.get('current_signals', []))
        if accused_self and self.role in ["Doctor", "Detective"]:
            return {
                "sender": self.name,
                "type": f"CLAIM_{self.role.upper()}",
                "target": None,
                "text": f"Wait! I am the {self.role}! Do not vote for me, I am helping the town!"
            }
            
        # If we suspect someone strongly (belief > 0.45)
        high_suspects = [p for p in suspects if self.beliefs.get(p, 0.0) > 0.45]
        if high_suspects:
            target = max(high_suspects, key=lambda p: self.beliefs.get(p, 0.0))
            prob_pct = int(self.beliefs[target] * 100)
            return {
                "sender": self.name,
                "type": "ACCUSE",
                "target": target,
                "text": f"Based on voting patterns and behavior, I suspect {target}. My probability estimate of them being Mafia is {prob_pct}%."
            }
            
        # If we trust someone strongly (belief < 0.08)
        trusted = [p for p in suspects if self.beliefs.get(p, 1.0) < 0.08]
        if trusted:
            target = random.choice(trusted)
            return {
                "sender": self.name,
                "type": "DEFEND",
                "target": target,
                "text": f"I believe {target} is innocent Town. Their behavior aligns with town objectives."
            }
            
        # Default claim villager
        return {
            "sender": self.name,
            "type": "CLAIM_VILLAGER",
            "target": None,
            "text": "I am a Villager. We need to look closely at who is deflecting votes."
        }
