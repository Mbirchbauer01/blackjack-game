# db.py
# SQLite database for player statistics.

import sqlite3
from typing import Optional

DB_FILE = "blackjack_stats.sqlite"


def init_db():
    """Create the player_stats table if it doesn't exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_stats (
            player_name TEXT PRIMARY KEY,
            wins INTEGER DEFAULT 0,
            losses INTEGER DEFAULT 0,
            pushes INTEGER DEFAULT 0,
            balance INTEGER DEFAULT 500
        )
    """)
    conn.commit()
    conn.close()

def get_stats(player_name: str) -> Optional[tuple]:
    """Get stats for a player. Returns (wins, losses, pushes, balance) or None."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT wins, losses, pushes, balance FROM player_stats WHERE player_name = ?",
        (player_name,)
    )
    result = cursor.fetchone()
    conn.close()
    return result
    return result


def update_stats(player_name: str, result: str):
    """Update stats for a player. result is 'win', 'loss', or 'push'."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Check if player exists
    cursor.execute(
        "SELECT * FROM player_stats WHERE player_name = ?",
        (player_name,)
    )
    
    if cursor.fetchone() is None:
        # Insert new player with starting balance of $500
        cursor.execute(
            "INSERT INTO player_stats (player_name, wins, losses, pushes, balance) VALUES (?, 0, 0, 0, 500)",
            (player_name,)
        )
    
    # Update the appropriate column
    if result == "win":
        cursor.execute(
            "UPDATE player_stats SET wins = wins + 1 WHERE player_name = ?",
            (player_name,)
        )
    elif result == "loss":
        cursor.execute(
            "UPDATE player_stats SET losses = losses + 1 WHERE player_name = ?",
            (player_name,)
        )
    elif result == "push":
        cursor.execute(
            "UPDATE player_stats SET pushes = pushes + 1 WHERE player_name = ?",
            (player_name,)
        )
    
    conn.commit()
    conn.close()


def get_balance(player_name: str) -> int:
    """Get the current balance for a player."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT balance FROM player_stats WHERE player_name = ?",
        (player_name,)
    )
    result = cursor.fetchone()
    conn.close()
    
    if result is None:
        # Create new player with starting balance
        update_stats(player_name, "push")  # Just to create the record
        return 500
    return result[0]


def update_balance(player_name: str, amount: int):
    """Update player's balance. Amount can be positive (win) or negative (loss)."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Ensure player exists
    cursor.execute(
        "SELECT * FROM player_stats WHERE player_name = ?",
        (player_name,)
    )
    
    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO player_stats (player_name, wins, losses, pushes, balance) VALUES (?, 0, 0, 0, 500)",
            (player_name,)
        )
    
    cursor.execute(
        "UPDATE player_stats SET balance = balance + ? WHERE player_name = ?",
        (amount, player_name)
    )
    
    conn.commit()
    conn.close()


def reset_player(player_name: str):
    """Reset a player's stats and balance to starting values."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute(
        "UPDATE player_stats SET wins = 0, losses = 0, pushes = 0, balance = 500 WHERE player_name = ?",
        (player_name,)
    )
    
    # If player doesn't exist, create them
    if cursor.rowcount == 0:
        cursor.execute(
            "INSERT INTO player_stats (player_name, wins, losses, pushes, balance) VALUES (?, 0, 0, 0, 500)",
            (player_name,)
        )
    
    conn.commit()
    conn.close()
