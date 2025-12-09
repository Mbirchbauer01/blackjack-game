# game.py
# Blackjack game logic

import random
from typing import List, Optional
from models import Card, SUITS, RANKS, hand_value


class BlackjackGame:
    """
    Controls deck, dealing, and outcome logic.
    States:
        "idle"     - waiting to deal
        "dealing"  - cards being dealt with animation
        "player"   - player's turn
        "dealer"   - dealer's turn
        "finished" - round finished
    """

    def __init__(self):
        self.deck: List[Card] = []
        self.player_hand: List[Card] = []
        self.dealer_hand: List[Card] = []
        self.split_hand: List[Card] = []  # For split hands
        self.state: str = "idle"
        self.last_result: Optional[str] = None  # "win" / "loss" / "push"
        self.split_result: Optional[str] = None  # Result for split hand
        self.current_bet: int = 0
        self.is_split: bool = False
        self.is_doubled: bool = False
        self.playing_split_hand: bool = False
        self.insurance_bet: int = 0  # Insurance bet amount
        self.insurance_offered: bool = False  # Whether insurance was offered this round
        self.insurance_result: Optional[str] = None  # "win" / "loss" for insurance
        self._build_and_shuffle_deck()

    # ---------- Deck and dealing ----------

    def _build_and_shuffle_deck(self):
        self.deck = [Card(rank, suit) for suit in SUITS for rank in RANKS]
        random.shuffle(self.deck)

    def deal_card(self) -> Card:
        if len(self.deck) < 10:
            self._build_and_shuffle_deck()
        return self.deck.pop()

    def start_round(self, bet: int):
        """Start a new round with the given bet. Cards will be dealt by GUI with animation."""
        self.player_hand = []
        self.dealer_hand = []
        self.split_hand = []
        self.current_bet = bet
        self.is_split = False
        self.is_doubled = False
        self.playing_split_hand = False
        self.state = "dealing"
        self.last_result = None
        self.split_result = None
        self.insurance_bet = 0
        self.insurance_offered = False
        self.insurance_result = None
    
    def add_card_to_player(self):
        """Add one card to player hand during dealing."""
        self.player_hand.append(self.deal_card())
    
    def add_card_to_dealer(self):
        """Add one card to dealer hand during dealing."""
        self.dealer_hand.append(self.deal_card())
    
    def finish_dealing(self):
        """Complete the dealing phase and start player's turn."""
        self.state = "player"
    
    def should_offer_insurance(self) -> bool:
        """Check if insurance should be offered (dealer showing Ace)."""
        return len(self.dealer_hand) >= 1 and self.dealer_hand[0].rank == "A"
    
    def place_insurance(self, amount: int) -> bool:
        """Place an insurance bet (max = half of main bet)."""
        max_insurance = self.current_bet // 2
        if amount <= 0 or amount > max_insurance:
            return False
        self.insurance_bet = amount
        self.insurance_offered = True
        return True
    
    def resolve_insurance(self) -> int:
        """Resolve insurance bet. Returns payout amount (0 if lost, 2:1 if won)."""
        if self.insurance_bet == 0:
            return 0
        
        # Check if dealer has blackjack (Ace + 10-value card)
        dealer_has_blackjack = self.is_blackjack(self.dealer_hand)
        
        if dealer_has_blackjack:
            # Insurance wins at 2:1
            self.insurance_result = "win"
            return self.insurance_bet * 2
        else:
            # Insurance loses
            self.insurance_result = "loss"
            return 0

    # ---------- Player actions ----------

    def can_split(self) -> bool:
        """Check if player can split (2 cards of equal value)."""
        if len(self.player_hand) != 2 or self.is_split:
            return False
        # Allow splitting equal-value cards (e.g., K-Q both worth 10)
        card1_value = 10 if self.player_hand[0].rank in ["J", "Q", "K"] else (11 if self.player_hand[0].rank == "A" else int(self.player_hand[0].rank))
        card2_value = 10 if self.player_hand[1].rank in ["J", "Q", "K"] else (11 if self.player_hand[1].rank == "A" else int(self.player_hand[1].rank))
        return card1_value == card2_value
    
    def can_double(self) -> bool:
        """Check if player can double down (exactly 2 cards only, first action)."""
        current_hand = self.split_hand if self.playing_split_hand else self.player_hand
        return len(current_hand) == 2
    
    def player_split(self):
        """Split the hand into two hands and automatically deal second cards."""
        if not self.can_split():
            return False
        self.is_split = True
        # Move second card to split hand
        self.split_hand = [self.player_hand.pop()]
        # Deal second card to each hand automatically
        self.player_hand.append(self.deal_card())
        self.split_hand.append(self.deal_card())
        return True
    
    def player_double(self):
        """Double down - double bet for this hand, take exactly one card, then stand."""
        if not self.can_double():
            return False
        
        # Note: We track that bet is doubled in current_bet
        # The GUI will need to subtract the original bet before doubling
        self.current_bet *= 2
        
        # Give exactly one card to the current hand
        if self.playing_split_hand:
            self.split_hand.append(self.deal_card())
            if hand_value(self.split_hand) > 21:
                self.split_result = "loss"
            # Automatically stand after doubling
            self.state = "dealer"
        else:
            self.player_hand.append(self.deal_card())
            if hand_value(self.player_hand) > 21:
                self.last_result = "loss"
                if self.is_split:
                    # First hand busted, move to split hand
                    self.playing_split_hand = True
                    return True
                else:
                    # Single hand busted, dealer wins
                    self.state = "dealer"
                    return True
            
            # After doubling on first hand, move to split hand if exists
            if self.is_split:
                self.playing_split_hand = True
            else:
                # Single hand, automatically stand
                self.state = "dealer"
        
        return True

    def player_hit(self):
        """Player takes a card."""
        if self.state != "player":
            return
        
        if self.playing_split_hand:
            self.split_hand.append(self.deal_card())
            if hand_value(self.split_hand) > 21:
                self.split_result = "loss"
                self.player_stand()
        else:
            self.player_hand.append(self.deal_card())
            if hand_value(self.player_hand) > 21:
                if self.is_split:
                    # First hand busted, move to split hand
                    self.last_result = "loss"
                    self.playing_split_hand = True
                else:
                    self.state = "finished"
                    self.last_result = "loss"

    def player_stand(self):
        """Player stands; move to next hand or dealer plays."""
        if self.state != "player":
            return
        
        if self.is_split and not self.playing_split_hand:
            # Move to split hand
            self.playing_split_hand = True
        else:
            # Dealer plays
            self.state = "dealer"
            self._dealer_play()

    # ---------- Dealer logic ----------

    def _dealer_play(self):
        """Dealer hits until 17 or higher."""
        while hand_value(self.dealer_hand) < 17:
            self.dealer_hand.append(self.deal_card())
        
        self.state = "finished"
        self._determine_winner()

    def _determine_winner(self):
        """Determine the outcome of the round."""
        dealer_val = hand_value(self.dealer_hand)
        dealer_has_blackjack = self.is_blackjack(self.dealer_hand)
        
        # Determine result for main hand
        if self.last_result != "loss":  # Not already busted
            player_val = hand_value(self.player_hand)
            player_has_blackjack = self.is_blackjack(self.player_hand)
            
            if player_val > 21:
                self.last_result = "loss"
            elif dealer_val > 21:
                self.last_result = "win"
            # Player blackjack vs dealer blackjack = push
            elif player_has_blackjack and dealer_has_blackjack:
                self.last_result = "push"
            # Player blackjack vs dealer 21 (not blackjack) = player wins
            elif player_has_blackjack and not dealer_has_blackjack:
                self.last_result = "win"
            # Dealer blackjack vs player non-blackjack = dealer wins
            elif dealer_has_blackjack and not player_has_blackjack:
                self.last_result = "loss"
            elif player_val > dealer_val:
                self.last_result = "win"
            elif dealer_val > player_val:
                self.last_result = "loss"
            else:
                self.last_result = "push"
        
        # Determine result for split hand if exists
        if self.is_split:
            if self.split_result != "loss":  # Not already busted
                split_val = hand_value(self.split_hand)
                split_has_blackjack = self.is_blackjack(self.split_hand)
                
                if split_val > 21:
                    self.split_result = "loss"
                elif dealer_val > 21:
                    self.split_result = "win"
                # Split hand blackjack vs dealer blackjack = push
                elif split_has_blackjack and dealer_has_blackjack:
                    self.split_result = "push"
                # Split hand blackjack vs dealer 21 (not blackjack) = player wins
                elif split_has_blackjack and not dealer_has_blackjack:
                    self.split_result = "win"
                # Dealer blackjack vs split hand non-blackjack = dealer wins
                elif dealer_has_blackjack and not split_has_blackjack:
                    self.split_result = "loss"
                elif split_val > dealer_val:
                    self.split_result = "win"
                elif dealer_val > split_val:
                    self.split_result = "loss"
                else:
                    self.split_result = "push"
    
    def get_payout(self) -> int:
        """Calculate total payout based on results."""
        payout = 0
        
        # Main hand
        if self.last_result == "win":
            # Check for blackjack (only if not doubled)
            if self.is_blackjack(self.player_hand) and not self.is_doubled:
                payout += int(self.current_bet * 1.5)  # Blackjack pays 3:2
            else:
                payout += self.current_bet  # Normal win pays 1:1
        elif self.last_result == "push":
            payout += 0  # Push returns bet (handled separately)
        
        # Split hand
        if self.is_split:
            if self.split_result == "win":
                # Check if split hand has blackjack
                if self.is_blackjack(self.split_hand):
                    payout += int(self.current_bet * 1.5)  # Blackjack pays 3:2
                else:
                    payout += self.current_bet  # Normal win pays 1:1
        
        return payout

    # ---------- Query methods ----------

    def get_player_total(self) -> int:
        return hand_value(self.player_hand)

    def get_dealer_total(self) -> int:
        return hand_value(self.dealer_hand)

    def get_dealer_visible_total(self) -> int:
        """Return total of dealer's first card only (for display during player turn)."""
        if not self.dealer_hand:
            return 0
        return hand_value([self.dealer_hand[0]])

    def is_blackjack(self, hand: List[Card]) -> bool:
        """Check if hand is a natural blackjack (21 with 2 cards)."""
        return len(hand) == 2 and hand_value(hand) == 21
    
    def get_current_hand(self) -> List[Card]:
        """Get the hand currently being played."""
        if self.playing_split_hand:
            return self.split_hand
        return self.player_hand
