#!/usr/bin/env python3
"""Football Manager Assistant prototype chatbot (CLI)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "players.json"


def load_players() -> list[dict[str, Any]]:
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def score_player_for_style(player: dict[str, Any], style: str) -> float:
    a = player["attributes"]
    style = style.lower().strip()
    weights = {
        "possession": {"passing": 0.35, "dribbling": 0.25, "work_rate": 0.15, "pace": 0.1, "physical": 0.15},
        "counter": {"pace": 0.35, "physical": 0.2, "shooting": 0.2, "work_rate": 0.15, "passing": 0.1},
        "high press": {"work_rate": 0.35, "aggression": 0.25, "pace": 0.2, "physical": 0.2},
        "low block": {"defending": 0.35, "physical": 0.25, "aggression": 0.15, "work_rate": 0.15, "passing": 0.1},
    }
    default = {"overall": 1.0}
    selected = weights.get(style, default)

    if "overall" in selected:
        return float(player["overall"])
    return sum(a[k] * w for k, w in selected.items())


def suggest_players(
    players: list[dict[str, Any]],
    position: str | None = None,
    max_budget_m: float | None = None,
    style: str = "possession",
    min_potential: int = 0,
) -> list[dict[str, Any]]:
    pool = players
    if position:
        position = position.upper().strip()
        pool = [p for p in pool if p["position"] == position]
    if max_budget_m is not None:
        pool = [p for p in pool if p["value_m"] <= max_budget_m]
    if min_potential:
        pool = [p for p in pool if p["potential"] >= min_potential]

    ranked = sorted(pool, key=lambda p: score_player_for_style(p, style), reverse=True)
    return ranked[:5]


def hidden_gems(players: list[dict[str, Any]], max_value_m: float = 25) -> list[dict[str, Any]]:
    gems = [p for p in players if p["value_m"] <= max_value_m and p["potential"] - p["overall"] >= 8]
    return sorted(gems, key=lambda p: (p["potential"] - p["overall"], -p["value_m"]), reverse=True)[:5]


def recommend_salary(player: dict[str, Any], club_level: str = "mid") -> int:
    multipliers = {"small": 0.85, "mid": 1.0, "big": 1.25}
    m = multipliers.get(club_level.lower().strip(), 1.0)
    market = player["wage_k"]
    growth = (player["potential"] - player["overall"]) * 1.5
    recommendation = int((market + growth) * m)
    return max(recommendation, 5)


def generate_trait(player: dict[str, Any]) -> str:
    a = player["attributes"]
    if a["aggression"] >= 85:
        return "Dives Into Tackles"
    if a["pace"] >= 88 and a["dribbling"] >= 80:
        return "Explosive Ball Carrier"
    if a["passing"] >= 82:
        return "Playmaker Vision"
    if a["defending"] >= 80 and a["physical"] >= 78:
        return "Defensive Anchor"
    if a["work_rate"] >= 85:
        return "Relentless Presser"
    return "Balanced Professional"


def tactical_ideas(style: str) -> str:
    ideas = {
        "possession": "Use a 4-3-3: build from the back, full-backs overlap, and recycle possession through a deep-lying playmaker.",
        "counter": "Use a 4-2-3-1: mid-block defending, vertical passes after regain, and pacey wide players attacking space.",
        "high press": "Use a 4-3-3: high defensive line, aggressive press triggers on full-backs, and fast counter-press after loss.",
        "low block": "Use a 5-3-2: compact central shape, force crosses, and break with direct balls to a target striker.",
    }
    return ideas.get(style.lower().strip(), "Try a balanced 4-2-3-1 with moderate pressing and flexible build-up tempo.")


def print_players(players: list[dict[str, Any]]) -> None:
    if not players:
        print("No matching players found.")
        return
    for p in players:
        trait = generate_trait(p)
        print(
            f"- {p['name']} ({p['position']}, {p['club']}): OVR {p['overall']}, POT {p['potential']}, "
            f"Value €{p['value_m']}m, Wage ~€{p['wage_k']}k/w, Trait: {trait}"
        )


def help_text() -> str:
    return (
        "\nCommands:\n"
        "  help\n"
        "  tactic <style>                      # possession | counter | high press | low block\n"
        "  find <position> <budget_m> <style> <min_potential>\n"
        "  gems [max_value_m]\n"
        "  salary <player_name> <small|mid|big>\n"
        "  trait <player_name>\n"
        "  players                             # list all sample players\n"
        "  quit\n"
    )


def find_by_name(players: list[dict[str, Any]], name: str) -> dict[str, Any] | None:
    name = name.lower().strip()
    for p in players:
        if p["name"].lower() == name:
            return p
    for p in players:
        if name in p["name"].lower():
            return p
    return None


def run_chatbot() -> None:
    players = load_players()
    print("Football Manager Assistant Prototype")
    print("Type 'help' for commands.")

    while True:
        raw = input("\nYou> ").strip()
        if not raw:
            continue
        parts = raw.split()
        cmd = parts[0].lower()

        if cmd in {"quit", "exit"}:
            print("Bot> Good luck with your save!")
            break

        if cmd == "help":
            print(help_text())
        elif cmd == "players":
            print_players(players)
        elif cmd == "tactic":
            style = " ".join(parts[1:]) if len(parts) > 1 else "balanced"
            print(f"Bot> {tactical_ideas(style)}")
        elif cmd == "find":
            if len(parts) < 5:
                print("Bot> Usage: find <position> <budget_m> <style> <min_potential>")
                continue
            position = parts[1]
            budget_m = float(parts[2])
            style = parts[3]
            min_potential = int(parts[4])
            results = suggest_players(players, position, budget_m, style, min_potential)
            print("Bot> Best options:")
            print_players(results)
        elif cmd == "gems":
            max_value = float(parts[1]) if len(parts) > 1 else 25
            print(f"Bot> Hidden gems under €{max_value}m:")
            print_players(hidden_gems(players, max_value))
        elif cmd == "salary":
            if len(parts) < 3:
                print("Bot> Usage: salary <player_name> <small|mid|big>")
                continue
            level = parts[-1]
            name = " ".join(parts[1:-1])
            player = find_by_name(players, name)
            if not player:
                print("Bot> Player not found in sample database.")
                continue
            wage = recommend_salary(player, level)
            print(f"Bot> Suggested weekly wage for {player['name']}: ~€{wage}k")
        elif cmd == "trait":
            if len(parts) < 2:
                print("Bot> Usage: trait <player_name>")
                continue
            name = " ".join(parts[1:])
            player = find_by_name(players, name)
            if not player:
                print("Bot> Player not found in sample database.")
                continue
            print(f"Bot> {player['name']} trait suggestion: {generate_trait(player)}")
        else:
            print("Bot> Unknown command. Type 'help' for available commands.")


if __name__ == "__main__":
    run_chatbot()
