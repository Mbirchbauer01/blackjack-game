# models.py
# Card and hand helpers for Blackjack.

from dataclasses import dataclass
from typing import List

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]


@dataclass
class Card:
    rank: str
    suit: str

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"


def hand_value(hand: List[Card]) -> int:
    """Calculate the best Blackjack value for a hand (Aces as 1 or 11)."""
    value = 0
    aces = 0

    for card in hand:
        if card.rank in ["J", "Q", "K"]:
            value += 10
        elif card.rank == "A":
            value += 11
            aces += 1
        else:
            value += int(card.rank)

    # Adjust Aces from 11 to 1 if needed
    while value > 21 and aces > 0:
        value -= 10
        aces -= 1

    return value


def hand_value_display(hand: List[Card]) -> str:
    """Return display string for hand value, showing both values if Ace is present."""
    if not hand:
        return ""
    
    # Calculate value with all aces as 1
    low_value = 0
    has_ace = False
    
    for card in hand:
        if card.rank in ["J", "Q", "K"]:
            low_value += 10
        elif card.rank == "A":
            low_value += 1
            has_ace = True
        else:
            low_value += int(card.rank)
    
    # If no ace or low value already > 21, just show single value
    if not has_ace or low_value > 11:
        return str(low_value)
    
    # Calculate high value (one ace as 11)
    high_value = low_value + 10
    
    # If high value busts, just show low value
    if high_value > 21:
        return str(low_value)
    
    # If it's exactly 21 (blackjack or 21), just show 21
    if high_value == 21:
        return "21"
    
    # Show both values
    return f"{low_value}/{high_value}"


def hand_to_string(hand: List[Card]) -> str:
    return " ".join(str(c) for c in hand)
