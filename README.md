# 🕵️ Mafia vs Villagers: AI Game Theory Simulator

An AI-powered social deduction game built using **Python**, **Streamlit**, **Bayesian AI**, and **Game Theory**. The application allows users to play an interactive game of Mafia against intelligent AI agents or observe fully autonomous AI simulations with real-time analytics and visualizations.

---

# 📖 Project Overview

Mafia (also known as Werewolf) is a popular multiplayer social deduction game where players must identify hidden adversaries through discussion, voting, and strategic reasoning.

This project simulates the game using multiple Artificial Intelligence strategies including Bayesian reasoning, aggressive behavior, defensive strategies, and random decision-making.

Players can:

- 🎮 Play against AI opponents
- 🤖 Watch AI vs AI simulations
- 📊 Analyze game statistics
- 📈 Visualize AI belief updates
- 🗄️ Store match history in SQLite

---

# ✨ Features

## 🎮 Interactive Gameplay

- Play as:
  - Villager
  - Mafia
  - Doctor
  - Detective

- AI-controlled opponents
- Multiple game rounds
- Discussion and voting phases
- Night actions
- Win detection

---

## 🤖 AI Simulation Mode

Watch autonomous AI players compete using different strategies.

Supported AI Strategies:

- Bayesian AI
- Aggressive AI
- Defensive AI
- Random AI

Simulation includes:

- Day discussions
- Voting
- Night actions
- Automatic winner detection

---

## 🧠 Bayesian AI

The Bayesian AI continuously updates its belief about each player's probability of being Mafia.

Features include:

- Probability updates
- Suspicion tracking
- Evidence-based reasoning
- Dynamic belief visualization

---

## 📊 Statistics Dashboard

Displays:

- Total Matches
- Mafia Win Rate
- Town Win Rate
- Average Match Length
- Strategy Performance
- Recent Match History

---

## 📈 Data Visualization

Interactive charts include:

- Win Rate Graph
- Match Length Distribution
- Strategy Comparison
- Bayesian Belief Trajectory

---

## 💾 Database Logging

Every game stores:

- Match Details
- Player Roles
- AI Strategy
- Voting Records
- Match Duration
- Winner

SQLite is used as the backend database.

---

# 🎯 Roles

| Role | Ability |
|------|----------|
| 🕵️ Mafia | Eliminates one player every night |
| 👨 Villager | Finds and votes out Mafia |
| 🩺 Doctor | Protects one player every night |
| 🔎 Detective | Investigates one player every night |

---

# 🧠 AI Strategies

### Bayesian AI

Uses Bayesian probability to estimate the likelihood that each player is Mafia.

---

### Aggressive AI

- Frequently accuses players
- Votes aggressively
- High-risk strategy

---

### Defensive AI

- Avoids confrontation
- Protects itself
- Votes conservatively

---

### Random AI

Makes random decisions to simulate unpredictable behavior.

---

# 🛠️ Technology Stack

## Programming Language

- Python

## Frontend

- Streamlit

## Artificial Intelligence

- Bayesian Inference
- Game Theory
- Decision Making

## Database

- SQLite

## Visualization

- Matplotlib
- Pandas
- NumPy

---

# 📂 Project Structure

```
mafia-game/
│
├── ai/
│   ├── bayesian_ai.py
│
├── database/
│   ├── db.py
│
├── game/
│   ├── engine.py
│   ├── day_phase.py
│   ├── night_phase.py
│
├── graphs/
│   ├── plots.py
│
├── app.py
├── run_simulations.py
├── requirements.txt
├── README.md
└── mafia.db
```

---

# 🎮 Game Workflow

```
Start Game
      │
      ▼
Assign Roles
      │
      ▼
Discussion Phase
      │
      ▼
Voting Phase
      │
      ▼
Night Phase
      │
      ▼
Bayesian Belief Update
      │
      ▼
Statistics Update
      │
      ▼
Winner Detection
```

---

# 🚀 Installation

## Clone Repository

```bash
git clone https://github.com/karthik15072004/mafia-game.git
```

---

## Navigate to Project

```bash
cd mafia-game
```

---

## Create Virtual Environment

```bash
python -m venv venv
```

---

## Activate Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run the Application

```bash
streamlit run app.py
```

---

# 📊 Features Included

- Interactive Game
- AI vs AI Simulation
- Bayesian Belief Tracking
- Game Statistics
- Win Rate Analysis
- Strategy Comparison
- SQLite Database Logging
- Live Dashboard
- Modern Dark Theme UI

---

# 📈 Dashboard Metrics

- Total Matches
- Mafia Win Percentage
- Town Win Percentage
- Average Match Duration
- AI Strategy Performance
- Match History

---

# 🔮 Future Enhancements

- Multiplayer Online Support
- Reinforcement Learning Agents
- Large Language Model (LLM) Players
- Voice Chat Integration
- Tournament Mode
- Elo Rating System
- Cloud Deployment
- Mobile Version

---

# 📸 Screenshots

Add screenshots of:

- Home Screen
- Interactive Play
- AI Simulation
- Statistics Dashboard
- Bayesian Belief Graph
- Match Results

---

# 👨‍💻 Author

**Karthik Kumar**

M.Tech in Data Science  
Vellore Institute of Technology (VIT), Vellore

GitHub: https://github.com/karthik15072004

---

# ⭐ Support

If you found this project useful, please consider giving this repository a ⭐ on GitHub.

---

# 📜 License

This project is developed for educational and research purposes under the MIT License.
