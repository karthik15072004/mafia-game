import random
from game.engine import run_full_simulation_game

PLAYER_NAMES = ["Arthur", "Beatrice", "Charles", "Diana", "Ethan", "Fiona"]
STRATEGIES = ["Random", "Aggressive", "Defensive", "Bayesian"]

def run_simulations(n=100):
    print(f"Starting {n} automated game simulations...")
    results = {"Town": 0, "Mafia": 0}
    for i in range(n):
        # Assign strategies randomly to the players
        player_strategies = {name: random.choice(STRATEGIES) for name in PLAYER_NAMES}
        summary = run_full_simulation_game(PLAYER_NAMES, player_strategies)
        winner = summary['winner']
        results[winner] = results.get(winner, 0) + 1
        if (i+1) % 10 == 0:
            print(f"Completed {i+1} games: Town Wins = {results['Town']}, Mafia Wins = {results['Mafia']}")
            
    print("\nSimulation Statistics:")
    print(f"Total Matches: {n}")
    print(f"Town Wins: {results['Town']} ({results['Town']/n*100:.1f}%)")
    print(f"Mafia Wins: {results['Mafia']} ({results['Mafia']/n*100:.1f}%)")
    print("Database populated successfully.")

if __name__ == "__main__":
    run_simulations(100)
