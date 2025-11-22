# engine.py
import random
from typing import Dict, Optional

# Game keys list (10 games)
GAME_KEYS = [
    "WINGO",
    "K3",
    "DRAGONTIGER",
    "BRAWLPIRATES",
    "FIVED",
    "COLORGAME",
    "FOOTBALL",
    "DICE",
    "COINFLIP",
    "BASKETBALL",
]


def _rand_choice(seq):
    return random.choice(seq)


# ----------------- Helper formatters ----------------- #

def wingo_result_from_number(number: int) -> str:
    """0–9 → '4 (SMALL • GREEN 💚)'"""
    size = "SMALL" if number <= 4 else "BIG"
    if number in (0, 5):
        color = "PURPLE 💜"
    elif number % 2 == 0:
        color = "GREEN 💚"
    else:
        color = "RED ❤️"
    return f"{number} ({size} • {color})"


def k3_result_from_total(total: int) -> str:
    """3–18 → '7 SMALL ❤️' / '10 BIG 💚'"""
    size = "SMALL" if total <= 9 else "BIG"
    emoji = "❤️" if size == "SMALL" else "💚"
    return f"{total} {size} {emoji}"


def dice_result_from_value(value: int) -> str:
    """1–6 → '3 SMALL 🖤' / '6 BIG 🖤'"""
    if value == 1:
        return "1 SMALL ❤️"
    elif value == 2:
        return "2 SMALL 💚"
    elif value == 3:
        return "3 SMALL 🖤"
    elif value == 4:
        return "4 BIG ❤️"
    elif value == 5:
        return "5 BIG 💚"
    else:
        return "6 BIG 🖤"


# ----------------- Main generator ----------------- #

def generate_results_for_games(
    fixed_overrides: Optional[Dict[str, str]] = None
) -> Dict[str, str]:
    """
    Auto 60-sec round ke liye saare games ka fun result.
    fixed_overrides: {GAME_KEY: formatted_text}  # sirf is round ke liye
    """
    fixed_overrides = fixed_overrides or {}
    results: Dict[str, str] = {}

    # 1) WINGO
    if "WINGO" in GAME_KEYS:
        if "WINGO" in fixed_overrides:
            results["WINGO"] = fixed_overrides["WINGO"]
        else:
            n = random.randint(0, 9)
            results["WINGO"] = wingo_result_from_number(n)

    # 2) K3
    if "K3" in GAME_KEYS:
        if "K3" in fixed_overrides:
            results["K3"] = fixed_overrides["K3"]
        else:
            total = random.randint(3, 18)
            results["K3"] = k3_result_from_total(total)

    # 3) DRAGON vs TIGER
    if "DRAGONTIGER" in GAME_KEYS:
        if "DRAGONTIGER" in fixed_overrides:
            results["DRAGONTIGER"] = fixed_overrides["DRAGONTIGER"]
        else:
            results["DRAGONTIGER"] = _rand_choice(
                ["DRAGON 🐉", "TIGER 🐯", "TIE ⚖️"]
            )

    # 4) BRAWL PIRATES
    if "BRAWLPIRATES" in GAME_KEYS:
        if "BRAWLPIRATES" in fixed_overrides:
            results["BRAWLPIRATES"] = fixed_overrides["BRAWLPIRATES"]
        else:
            results["BRAWLPIRATES"] = _rand_choice(
                ["TREASURE 💰", "COMBO ⚔️", "SKULL ☠️"]
            )

    # 5) 5D
    if "FIVED" in GAME_KEYS:
        if "FIVED" in fixed_overrides:
            results["FIVED"] = fixed_overrides["FIVED"]
        else:
            num = "".join(str(random.randint(0, 9)) for _ in range(5))
            results["FIVED"] = num

    # 6) COLOR GAME
    if "COLORGAME" in GAME_KEYS:
        if "COLORGAME" in fixed_overrides:
            results["COLORGAME"] = fixed_overrides["COLORGAME"]
        else:
            results["COLORGAME"] = _rand_choice(["💚 GREEN", "♥️ RED", "💙 BLUE"])

    # 7) FOOTBALL (GOAL / MISS)
    if "FOOTBALL" in GAME_KEYS:
        if "FOOTBALL" in fixed_overrides:
            results["FOOTBALL"] = fixed_overrides["FOOTBALL"]
        else:
            results["FOOTBALL"] = _rand_choice(["⚽ GOAL", "❌ MISS"])

    # 8) DICE
    if "DICE" in GAME_KEYS:
        if "DICE" in fixed_overrides:
            results["DICE"] = fixed_overrides["DICE"]
        else:
            v = random.randint(1, 6)
            results["DICE"] = dice_result_from_value(v)

    # 9) COIN FLIP
    if "COINFLIP" in GAME_KEYS:
        if "COINFLIP" in fixed_overrides:
            results["COINFLIP"] = fixed_overrides["COINFLIP"]
        else:
            side = _rand_choice(["HEADS 🪙", "TAILS 🪙"])
            results["COINFLIP"] = side

    # 10) BASKETBALL (GOAL / MISS)
    if "BASKETBALL" in GAME_KEYS:
        if "BASKETBALL" in fixed_overrides:
            results["BASKETBALL"] = fixed_overrides["BASKETBALL"]
        else:
            results["BASKETBALL"] = _rand_choice(["🏀 GOAL", "❌ MISS"])

    return results


def format_results_message(period: int, results: Dict[str, str]) -> str:
    """
    Auto 60-sec combined message – Option A style.
    """
    lines = []
    lines.append(f"🎮 FUN RESULT ROUND – #{period:05d}\n")
    lines.append("⏱ Auto Mode: Har 60 second me new fun results\n")

    order = [
        "WINGO",
        "K3",
        "DRAGONTIGER",
        "BRAWLPIRATES",
        "FIVED",
        "COLORGAME",
        "FOOTBALL",
        "DICE",
        "COINFLIP",
        "BASKETBALL",
    ]

    name_map = {
        "WINGO": "Wingo",
        "K3": "K3",
        "DRAGONTIGER": "Dragon vs Tiger",
        "BRAWLPIRATES": "Brawl Pirates",
        "FIVED": "5D",
        "COLORGAME": "Color Game",
        "FOOTBALL": "Football",
        "DICE": "Dice",
        "COINFLIP": "Coin Flip",
        "BASKETBALL": "Basketball",
    }

    for key in order:
        if key in results:
            lines.append(f"• {name_map[key]} → {results[key]}")

    lines.append(
        "\n⚠️ Note: Ye sirf random fun simulator hai (testing & entertainment only)."
    )
    return "\n".join(lines)
