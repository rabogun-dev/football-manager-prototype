# Football Manager Assistant (Prototype Chatbot)

This repository now includes a runnable prototype chatbot for football-management-style career saves.

## What it can do
- Suggest players by **position**, **budget**, **style**, and **minimum potential**.
- Find **hidden gems** (cheap players with high growth potential).
- Recommend realistic-ish **salary offers** based on club size.
- Suggest tactical setups for styles like possession, counter, high press, and low block.
- Generate simple player **personality/behavior traits** from attributes (e.g., aggression => "Dives Into Tackles").

## Run
```bash
python3 src/chatbot.py
```

## Example commands inside chatbot
```text
help
players
tactic possession
find ST 40 counter 82
gems 25
salary Benjamin Sesko big
trait Alejandro Balde
quit
```

## Data source
This is a small local sample dataset for prototyping only (`data/players.json`).
You can expand this file with real data exports from SoFIFA/FIFA CM/FMInside formats.
