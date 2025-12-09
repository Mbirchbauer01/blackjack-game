# gui.py
# Tkinter GUI for Blackjack game with betting and animations.

import tkinter as tk
from tkinter import messagebox
from typing import Optional
from PIL import Image, ImageTk
import os

from game import BlackjackGame
import db
from models import hand_to_string, hand_value, hand_value_display


class BlackjackApp(tk.Frame):
    def __init__(self, master):
        super().__init__(master, padx=10, pady=10)
        self.master = master
        self.pack()

        self.game: Optional[BlackjackGame] = None
        self.player_name_var = tk.StringVar(value="Player1")
        self.balance_var = tk.StringVar()
        self.current_bet_var = tk.StringVar(value="$0")

        self.player_cards_var = tk.StringVar()
        self.dealer_cards_var = tk.StringVar()
        self.split_cards_var = tk.StringVar()
        self.status_var = tk.StringVar()
        self.player_total_var = tk.StringVar()
        self.dealer_total_var = tk.StringVar()
        self.split_total_var = tk.StringVar()
        self.stats_var = tk.StringVar()

        self.current_bet = 0
        self.last_bet = 0  # Track last bet for re-bet feature
        self.dealing_step = 0
        self.animation_id = None

        # Card image storage
        self.card_images = {}
        self.card_back_image = None
        self._load_card_images()
        
        # Chip image storage
        self.chip_images = {}
        self._load_chip_images()

        # Card display labels
        self.dealer_card_labels = []
        self.player_card_labels = []
        self.split_card_labels = []
        
        # Card container frames (will be set during _build_widgets)
        self.dealer_cards_frame = None
        self.player_cards_frame = None
        self.split_cards_frame = None

        self._build_widgets()
        db.init_db()
        self._refresh_stats()

    # ---------- Card Image Loading ----------

    def _load_card_images(self):
        """Load all card images into memory"""
        cards_dir = os.path.join(os.path.dirname(__file__), 'cards')
        print(f"Loading card images from: {cards_dir}")
        
        # Load card back
        try:
            back_img = Image.open(os.path.join(cards_dir, 'back.png'))
            back_img = back_img.resize((80, 112), Image.Resampling.LANCZOS)
            self.card_back_image = ImageTk.PhotoImage(back_img)
            print("✓ Loaded card back")
        except Exception as e:
            print(f"✗ Error loading card back: {e}")
            self.card_back_image = None
        
        # Load all card faces
        suits = ['♠', '♥', '♦', '♣']
        ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        
        for suit in suits:
            for rank in ranks:
                try:
                    filename = f'{rank}{suit}.png'
                    filepath = os.path.join(cards_dir, filename)
                    img = Image.open(filepath)
                    img = img.resize((80, 112), Image.Resampling.LANCZOS)
                    self.card_images[f'{rank}{suit}'] = ImageTk.PhotoImage(img)
                except Exception as e:
                    print(f"Error loading card {rank}{suit}: {e}")
    
    def _load_chip_images(self):
        """Load poker chip images"""
        chips_dir = os.path.join(os.path.dirname(__file__), 'chips')
        chip_values = [1, 5, 25, 100, 500]
        
        for value in chip_values:
            try:
                filepath = os.path.join(chips_dir, f'{value}.png')
                img = Image.open(filepath)
                img = img.resize((50, 50), Image.Resampling.LANCZOS)
                self.chip_images[value] = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"Error loading chip ${value}: {e}")

    # ---------- GUI building ----------

    def _build_widgets(self):
        # Player name and balance
        top_frame = tk.Frame(self)
        top_frame.pack(anchor="w", pady=(0, 10))

        tk.Label(top_frame, text="Player:").pack(side="left")
        tk.Entry(top_frame, textvariable=self.player_name_var, width=15).pack(
            side="left", padx=5
        )
        tk.Button(top_frame, text="Load Stats", command=self._refresh_stats).pack(
            side="left", padx=5
        )
        tk.Label(top_frame, text="Balance:", font=("Arial", 12, "bold")).pack(
            side="left", padx=(20, 5)
        )
        tk.Label(top_frame, textvariable=self.balance_var, font=("Arial", 12, "bold"), fg="green").pack(
            side="left"
        )

        # Betting frame
        bet_frame = tk.LabelFrame(self, text="Place Your Bet", padx=10, pady=10, bg="#1a1a1a", fg="white", font=("Arial", 11, "bold"))
        bet_frame.pack(fill="x", pady=5)

        tk.Label(bet_frame, text="Current Bet:", font=("Arial", 14, "bold"), bg="#1a1a1a", fg="white").pack(side="left")
        bet_display = tk.Label(bet_frame, textvariable=self.current_bet_var, font=("Arial", 28, "bold"), 
                               bg="#000000", fg="#00FF00", width=8, relief="sunken", bd=3)
        bet_display.pack(side="left", padx=15, pady=5)

        # Chip buttons
        chip_frame = tk.Frame(bet_frame, bg="#1a1a1a")
        chip_frame.pack(side="left", padx=20)
        
        chip_values = [5, 25, 100, 500]
        for chip_value in chip_values:
            if chip_value in self.chip_images:
                btn = tk.Button(
                    chip_frame,
                    image=self.chip_images[chip_value],
                    command=lambda c=chip_value: self._add_bet(c),
                    relief="raised",
                    bd=3,
                    bg="#2a2a2a",
                    activebackground="#3a3a3a"
                )
                btn.image = self.chip_images[chip_value]
                btn.pack(side="left", padx=3)
            else:
                # Fallback to text button if image not loaded
                tk.Button(
                    chip_frame, 
                    text=f"${chip_value}", 
                    command=lambda c=chip_value: self._add_bet(c),
                    width=7,
                    height=2,
                    bg="#FFD700",
                    fg="black",
                    font=("Arial", 12, "bold"),
                    relief="raised",
                    bd=4,
                    activebackground="#FFFFFF",
                    activeforeground="black"
                ).pack(side="left", padx=3)
        
        tk.Button(bet_frame, text="Clear Bet", command=self._clear_bet, width=10, height=2, 
                  bg="#FF6F00", fg="black", font=("Arial", 11, "bold"), relief="raised", bd=4,
                  activebackground="#FFFFFF", activeforeground="black").pack(side="left", padx=5)

        # Dealer frame
        dealer_frame = tk.LabelFrame(self, text="DEALER", padx=15, pady=10, bg="#8B0000", fg="white", 
                                     font=("Arial", 12, "bold"), relief="ridge", bd=3)
        dealer_frame.pack(fill="x", pady=5)

        # Dealer cards container
        self.dealer_cards_frame = tk.Frame(dealer_frame, bg="#8B0000")
        self.dealer_cards_frame.grid(row=0, column=0, columnspan=2, pady=5)
        
        tk.Label(dealer_frame, text="Total:", font=("Arial", 12, "bold"), bg="#8B0000", fg="white").grid(row=1, column=0, sticky="w")
        tk.Label(dealer_frame, textvariable=self.dealer_total_var, font=("Arial", 16, "bold"), bg="#8B0000", fg="#00FF00").grid(
            row=1, column=1, sticky="w", padx=10
        )

        # Player frame
        self.player_frame = tk.LabelFrame(self, text="PLAYER", padx=15, pady=10, bg="#006400", fg="white", 
                                     font=("Arial", 12, "bold"), relief="ridge", bd=3)
        self.player_frame.pack(fill="x", pady=5)

        # Player cards container
        self.player_cards_frame = tk.Frame(self.player_frame, bg="#006400")
        self.player_cards_frame.grid(row=0, column=0, columnspan=2, pady=5)
        
        tk.Label(self.player_frame, text="Total:", font=("Arial", 12, "bold"), bg="#006400", fg="white").grid(row=1, column=0, sticky="w")
        tk.Label(self.player_frame, textvariable=self.player_total_var, font=("Arial", 16, "bold"), bg="#006400", fg="#00FF00").grid(
            row=1, column=1, sticky="w", padx=10
        )

        # Split hand frame (hidden initially)
        self.split_frame = tk.LabelFrame(self, text="SPLIT HAND", padx=15, pady=10, bg="#004D40", fg="white", 
                                        font=("Arial", 12, "bold"), relief="ridge", bd=3)
        
        # Split cards container
        self.split_cards_frame = tk.Frame(self.split_frame, bg="#004D40")
        self.split_cards_frame.grid(row=0, column=0, columnspan=2, pady=5)
        
        tk.Label(self.split_frame, text="Total:", font=("Arial", 12, "bold"), bg="#004D40", fg="white").grid(row=1, column=0, sticky="w")
        tk.Label(self.split_frame, textvariable=self.split_total_var, font=("Arial", 16, "bold"), bg="#004D40", fg="#00FF00").grid(
            row=1, column=1, sticky="w", padx=10
        )

        # Status
        status_label = tk.Label(self, textvariable=self.status_var, font=("Arial", 18, "bold"), 
                                bg="#000080", fg="#FFFF00", height=2, relief="ridge", bd=4)
        status_label.pack(pady=10, fill="x", padx=5)

        # Action buttons
        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        self.deal_btn = tk.Button(button_frame, text="DEAL", command=self._on_deal, width=12, height=3, 
                                   bg="#00BFFF", fg="black", font=("Arial", 13, "bold"), relief="raised", bd=4,
                                   activebackground="#FFFFFF", activeforeground="black")
        self.deal_btn.grid(row=0, column=0, padx=5)

        self.rebet_btn = tk.Button(button_frame, text="RE-BET", command=self._rebet, width=12, height=3,
                                    bg="#00BFFF", fg="black", font=("Arial", 13, "bold"), relief="raised", bd=4,
                                    activebackground="#FFFFFF", activeforeground="black")
        self.rebet_btn.grid(row=1, column=0, padx=5, pady=(5, 0))

        self.hit_btn = tk.Button(button_frame, text="HIT", command=self._on_hit, width=12, height=3,
                                  state="disabled", bg="#32CD32", fg="black", font=("Arial", 13, "bold"), 
                                  relief="raised", bd=4, disabledforeground="#555555")
        self.hit_btn.grid(row=0, column=1, padx=5)

        self.stand_btn = tk.Button(button_frame, text="STAND", command=self._on_stand, width=12, height=3,
                                    state="disabled", bg="#FF6347", fg="black", font=("Arial", 13, "bold"), 
                                    relief="raised", bd=4, disabledforeground="#555555")
        self.stand_btn.grid(row=0, column=2, padx=5)

        self.double_btn = tk.Button(button_frame, text="DOUBLE", command=self._on_double, width=12, height=3,
                                     state="disabled", bg="#FFA500", fg="black", font=("Arial", 13, "bold"), 
                                     relief="raised", bd=4, disabledforeground="#555555")
        self.double_btn.grid(row=0, column=3, padx=5)

        self.split_btn = tk.Button(button_frame, text="SPLIT", command=self._on_split, width=12, height=3,
                                    state="disabled", bg="#DA70D6", fg="black", font=("Arial", 13, "bold"), 
                                    relief="raised", bd=4, disabledforeground="#555555")
        self.split_btn.grid(row=0, column=4, padx=5)

        # Restart button (separate row, spanning all columns)
        self.restart_btn = tk.Button(button_frame, text="🔄 RESTART", command=self._restart_game, width=62, height=2,
                                     bg="#FF1493", fg="black", font=("Arial", 12, "bold"), 
                                     relief="raised", bd=4, activebackground="#FFFFFF", activeforeground="black")
        self.restart_btn.grid(row=2, column=0, columnspan=5, padx=5, pady=(10, 0))

        # Stats
        stats_frame = tk.LabelFrame(self, text="Statistics", padx=10, pady=5)
        stats_frame.pack(fill="x", pady=5)
        tk.Label(stats_frame, textvariable=self.stats_var, font=("Arial", 10)).pack()

    # ---------- Betting ----------

    def _add_bet(self, amount: int):
        """Add chip to current bet."""
        if self.game and self.game.state != "idle":
            return
        
        player_name = self.player_name_var.get().strip()
        if not player_name:
            messagebox.showerror("Error", "Please enter a player name first.")
            return
        
        balance = db.get_balance(player_name)
        if self.current_bet + amount > balance:
            messagebox.showerror("Insufficient Funds", f"You only have ${balance} remaining.")
            return
        
        if self.current_bet + amount < 2 and amount < 2:
            messagebox.showinfo("Minimum Bet", "Minimum bet is $2.")
            return
        
        self.current_bet += amount
        self.current_bet_var.set(f"${self.current_bet}")

    def _clear_bet(self):
        """Clear the current bet."""
        if self.game and self.game.state != "idle":
            return
        self.current_bet = 0
        self.current_bet_var.set("$0")
    
    def _rebet(self):
        """Re-bet the last bet amount."""
        if self.game and self.game.state != "idle":
            return
        
        if self.last_bet == 0:
            messagebox.showinfo("No Previous Bet", "No previous bet to repeat.")
            return
        
        player_name = self.player_name_var.get().strip()
        if not player_name:
            messagebox.showerror("Error", "Please enter a player name first.")
            return
        
        balance = db.get_balance(player_name)
        if self.last_bet > balance:
            messagebox.showerror("Insufficient Funds", f"You only have ${balance} remaining.")
            return
        
        self.current_bet = self.last_bet
        self.current_bet_var.set(f"${self.current_bet}")

    # ---------- Game actions ----------

    def _on_deal(self):
        """Start a new round with animated dealing."""
        player_name = self.player_name_var.get().strip()
        if not player_name:
            messagebox.showerror("Error", "Please enter a player name.")
            return
        
        if self.current_bet < 2:
            messagebox.showerror("Invalid Bet", "Minimum bet is $2.")
            return
        
        balance = db.get_balance(player_name)
        if self.current_bet > balance:
            messagebox.showerror("Insufficient Funds", f"You only have ${balance}.")
            return
        
        # Save current bet for re-bet feature
        self.last_bet = self.current_bet
        
        # Deduct bet from balance immediately
        db.update_balance(player_name, -self.current_bet)
        self._refresh_stats()
        
        # Start new game
        self.game = BlackjackGame()
        self.game.start_round(self.current_bet)
        
        # Hide split frame
        self.split_frame.pack_forget()
        
        # Clear displays
        self.player_cards_var.set("")
        self.dealer_cards_var.set("")
        self.split_cards_var.set("")
        self.player_total_var.set("")
        self.dealer_total_var.set("")
        self.split_total_var.set("")
        self.status_var.set("Dealing...")
        
        # Disable buttons during dealing
        self.deal_btn.config(state="disabled")
        self.hit_btn.config(state="disabled")
        self.stand_btn.config(state="disabled")
        self.double_btn.config(state="disabled")
        self.split_btn.config(state="disabled")
        
        # Start dealing animation
        self.dealing_step = 0
        self._deal_next_card()

    def _deal_next_card(self):
        """Deal cards one at a time with animation (Player, Dealer, Player, Dealer)."""
        if self.dealing_step == 0:
            # First card to player
            self.game.add_card_to_player()
            self._update_display()
            self.dealing_step = 1
            self.animation_id = self.after(500, self._deal_next_card)
        elif self.dealing_step == 1:
            # First card to dealer (visible)
            self.game.add_card_to_dealer()
            self._update_display()
            self.dealing_step = 2
            self.animation_id = self.after(500, self._deal_next_card)
        elif self.dealing_step == 2:
            # Second card to player
            self.game.add_card_to_player()
            self._update_display()
            self.dealing_step = 3
            self.animation_id = self.after(500, self._deal_next_card)
        elif self.dealing_step == 3:
            # Second card to dealer (face down)
            self.game.add_card_to_dealer()
            self.game.finish_dealing()
            self._update_display()  # Update after state changes to "player"
            
            # Check if insurance should be offered (dealer showing Ace)
            if self.game.should_offer_insurance():
                self.status_var.set("Dealer shows Ace - Insurance?")
                self._offer_insurance()
            # Check for blackjack
            elif self.game.is_blackjack(self.game.player_hand):
                self.status_var.set("🎉 BLACKJACK! 🎉")
                self._dealer_reveal_and_finish()
            else:
                self.status_var.set("Your turn!")
                self._enable_action_buttons()

    def _enable_action_buttons(self):
        """Enable appropriate action buttons based on game state."""
        self.hit_btn.config(state="normal")
        self.stand_btn.config(state="normal")
        
        # Enable double if possible
        if self.game.can_double():
            player_name = self.player_name_var.get().strip()
            balance = db.get_balance(player_name)
            # Only need enough to cover the additional bet (original bet already deducted)
            if balance >= self.game.current_bet:
                self.double_btn.config(state="normal")
        
        # Enable split if possible
        if self.game.can_split():
            player_name = self.player_name_var.get().strip()
            balance = db.get_balance(player_name)
            # Only need enough to cover the second hand bet (original bet already deducted)
            if balance >= self.game.current_bet:
                self.split_btn.config(state="normal")
    
    def _offer_insurance(self):
        """Show insurance dialog when dealer shows Ace."""
        max_insurance = self.game.current_bet // 2
        player_name = self.player_name_var.get().strip()
        balance = db.get_balance(player_name)
        
        # Create a top-level dialog
        insurance_dialog = tk.Toplevel(self.master)
        insurance_dialog.title("Insurance")
        insurance_dialog.geometry("450x220")
        insurance_dialog.resizable(False, False)
        insurance_dialog.configure(bg="#1a1a1a")
        
        # Center the dialog
        insurance_dialog.transient(self.master)
        insurance_dialog.grab_set()
        
        # Message
        msg_frame = tk.Frame(insurance_dialog, bg="#1a1a1a")
        msg_frame.pack(pady=20)
        
        tk.Label(msg_frame, text="Insurance?", 
                font=("Arial", 18, "bold"), 
                bg="#1a1a1a", fg="#FFD700").pack()
        tk.Label(msg_frame, 
                text=f"Dealer shows Ace. Take insurance for up to ${max_insurance}?",
                font=("Arial", 12),
                bg="#1a1a1a", fg="white").pack(pady=10)
        tk.Label(msg_frame,
                text="(Insurance pays 2:1 if dealer has Blackjack)",
                font=("Arial", 10, "italic"),
                bg="#1a1a1a", fg="#b0b0b0").pack()
        
        # Buttons
        btn_frame = tk.Frame(insurance_dialog, bg="#1a1a1a")
        btn_frame.pack(pady=20)
        
        def on_yes():
            if balance >= max_insurance and max_insurance > 0:
                self.game.place_insurance(max_insurance)
                db.update_balance(player_name, -max_insurance)
                self._refresh_stats()
                messagebox.showinfo("Insurance", f"Insurance placed: ${max_insurance}")
            insurance_dialog.destroy()
            self._continue_after_insurance()
        
        def on_no():
            insurance_dialog.destroy()
            self._continue_after_insurance()
        
        tk.Button(btn_frame, text="YES", command=on_yes, 
                 width=12, height=2, font=("Arial", 12, "bold"),
                 bg="#32CD32", fg="black").pack(side="left", padx=10)
        tk.Button(btn_frame, text="NO", command=on_no,
                 width=12, height=2, font=("Arial", 12, "bold"),
                 bg="#FF6347", fg="black").pack(side="left", padx=10)
    
    def _continue_after_insurance(self):
        """Continue game after insurance decision."""
        # Check if dealer has blackjack
        if self.game.is_blackjack(self.game.dealer_hand):
            # Dealer has blackjack - resolve immediately
            self.status_var.set("Dealer has BLACKJACK!")
            self._dealer_reveal_and_finish()
        elif self.game.is_blackjack(self.game.player_hand):
            # Player has blackjack
            self.status_var.set("🎉 BLACKJACK! 🎉")
            self._dealer_reveal_and_finish()
        else:
            # Continue normal play
            self.status_var.set("Your turn!")
            self._enable_action_buttons()

    def _on_hit(self):
        """Player hits."""
        self.game.player_hit()
        self._update_display()
        
        current_hand = self.game.get_current_hand()
        current_value = hand_value(current_hand)
        
        # Check if player busted
        if current_value > 21:
            if self.game.state == "finished" or (self.game.is_split and self.game.last_result == "loss" and self.game.split_result == "loss"):
                self.status_var.set("💥 BUST!")
                self._dealer_reveal_and_finish()
            elif self.game.playing_split_hand:
                self.status_var.set("Split hand busted! Dealer\'s turn...")
                self.after(1000, self._dealer_reveal_and_finish)
        # Check if player hit 21 - automatically stand
        elif current_value == 21:
            if self.game.is_split and not self.game.playing_split_hand:
                # First hand hit 21, move to split hand
                self.status_var.set("21! Moving to split hand...")
                self.game.player_stand()
                self._update_display()
                if self.game.can_double():
                    self.double_btn.config(state="normal")
                self.split_btn.config(state="disabled")
            else:
                # Hit 21 on last hand, move to dealer
                self.status_var.set("21! Dealer\'s turn...")
                self.game.player_stand()
                self.after(1000, self._dealer_reveal_and_finish)
        elif self.game.is_split and self.game.playing_split_hand:
            self.status_var.set("Playing split hand...")
            # Disable double and split for second hand
            self.double_btn.config(state="disabled")
            self.split_btn.config(state="disabled")

    def _on_stand(self):
        """Player stands."""
        if self.game.is_split and not self.game.playing_split_hand:
            # Move to split hand
            self.game.player_stand()
            self.status_var.set("Playing split hand...")
            self._update_display()
            # Re-enable double for split hand if applicable
            if self.game.can_double():
                self.double_btn.config(state="normal")
            self.split_btn.config(state="disabled")
        else:
            self.game.player_stand()
            self.status_var.set("Dealer\'s turn...")
            self.after(1000, self._dealer_reveal_and_finish)

    def _on_double(self):
        """Player doubles down."""
        player_name = self.player_name_var.get().strip()
        balance = db.get_balance(player_name)
        
        # Check if player has enough balance to double
        if balance < self.game.current_bet:
            messagebox.showerror("Insufficient Funds", "Not enough balance to double down.")
            return
        
        # Deduct additional bet amount for doubling
        db.update_balance(player_name, -self.game.current_bet)
        self._refresh_stats()
        
        self.game.player_double()
        self.current_bet_var.set(f"${self.game.current_bet}")
        self._update_display()
        
        # Disable all action buttons after doubling (can't hit/double/split again)
        self.hit_btn.config(state="disabled")
        self.stand_btn.config(state="disabled")
        self.double_btn.config(state="disabled")
        self.split_btn.config(state="disabled")
        
        # After double, automatically move to next action
        if self.game.state == "dealer":
            # Finished doubling, go to dealer
            self.status_var.set("Dealer\'s turn...")
            self.after(1000, self._dealer_reveal_and_finish)
        elif self.game.is_split and self.game.playing_split_hand:
            # Doubled on first hand of split, now play second hand
            self.status_var.set("Playing split hand...")
            self._update_display()
            # Re-enable buttons for split hand
            self.hit_btn.config(state="normal")
            self.stand_btn.config(state="normal")
            if self.game.can_double():
                self.double_btn.config(state="normal")

    def _on_split(self):
        """Player splits the hand."""
        player_name = self.player_name_var.get().strip()
        balance = db.get_balance(player_name)
        
        if balance < self.game.current_bet:
            messagebox.showerror("Insufficient Funds", "Not enough balance to split.")
            return
        
        # Deduct additional bet for second hand
        db.update_balance(player_name, -self.game.current_bet)
        self._refresh_stats()
        
        # Split and automatically deal second cards
        self.game.player_split()
        
        # Position split frame right after player frame (before status label)
        # Find the player frame in the children and pack split frame after it
        for i, child in enumerate(self.winfo_children()):
            if isinstance(child, tk.LabelFrame) and child.cget("text") == "PLAYER":
                # Pack split frame right after player frame
                self.split_frame.pack(fill="x", pady=5, after=child)
                break
        
        self._update_display()
        self.status_var.set("Playing first hand...")
        
        # Disable split button after splitting
        self.split_btn.config(state="disabled")
        
        # Enable double if still possible
        if self.game.can_double():
            self.double_btn.config(state="normal")

    def _dealer_reveal_and_finish(self):
        """Reveal dealer\'s cards and play out dealer\'s hand."""
        # If player already busted both hands, don't play dealer
        if self.game.is_split:
            if self.game.last_result == "loss" and self.game.split_result == "loss":
                # Still reveal hole card before finishing
                self._update_display()
                self._finish_round()
                return
        elif self.game.last_result == "loss" and hand_value(self.game.player_hand) > 21:
            # Still reveal hole card before finishing
            self._update_display()
            self._finish_round()
            return
        
        # Start dealer animation by first revealing the hole card
        self.game.state = "dealer"
        self._dealer_reveal_hole_card()
    
    def _dealer_reveal_hole_card(self):
        """Reveal dealer's hole card with animation."""
        self._update_display()
        
        # Wait 3 seconds before dealer starts hitting
        self.after(3000, self._dealer_play_animation)

    def _dealer_play_animation(self):
        """Animate dealer drawing cards one at a time."""
        if hand_value(self.game.dealer_hand) < 17:
            self.game.dealer_hand.append(self.game.deal_card())
            self._update_display()
            self.after(3000, self._dealer_play_animation)  # 3 second delay between dealer cards
        else:
            self.game.state = "finished"
            self.game._determine_winner()
            self._finish_round()  # No delay

    def _finish_round(self):
        """End the round and update balance."""
        self._show_result()
        self._update_balance()
        self._end_round()

    def _show_result(self):
        """Display the outcome message."""
        messages = []
        
        # Show insurance result if taken
        if self.game.insurance_bet > 0:
            if self.game.insurance_result == "win":
                messages.append(f"Insurance WON! +${self.game.insurance_bet * 2} 💰")
            else:
                messages.append(f"Insurance LOST -${self.game.insurance_bet}")
        
        if self.game.is_split:
            # Show both hands\' results
            if self.game.last_result == "win":
                messages.append("First hand: WIN! 🎉")
            elif self.game.last_result == "loss":
                messages.append("First hand: LOSS 💔")
            else:
                messages.append("First hand: PUSH 🤝")
            
            if self.game.split_result == "win":
                messages.append("Split hand: WIN! 🎉")
            elif self.game.split_result == "loss":
                messages.append("Split hand: LOSS 💔")
            else:
                messages.append("Split hand: PUSH 🤝")
            
            self.status_var.set(" | ".join(messages))
        else:
            main_message = ""
            if self.game.is_blackjack(self.game.player_hand):
                main_message = "🎉🎉 BLACKJACK! 3:2 PAYOUT! 🎉🎉"
            elif self.game.last_result == "win":
                main_message = "🎉 You WIN! 🎉"
            elif self.game.last_result == "loss":
                main_message = "💔 You LOSE!"
            elif self.game.last_result == "push":
                main_message = "🤝 PUSH - It\'s a tie!"
            
            if messages:  # If insurance result exists
                self.status_var.set(" | ".join(messages) + " | " + main_message)
            else:
                self.status_var.set(main_message)

    def _update_balance(self):
        """Update player\'s balance based on game outcome."""
        player_name = self.player_name_var.get().strip()
        
        # Calculate what to add back to balance
        # Bet was already deducted when dealing
        # For wins: return bet + winnings
        # For push: return bet only
        # For loss: nothing (bet already taken)
        
        bet_amount = self.game.current_bet
        amount_to_return = 0
        
        # Handle insurance payout first
        insurance_payout = self.game.resolve_insurance()
        if insurance_payout > 0:
            # Insurance won - add payout
            amount_to_return += insurance_payout
        
        if self.game.is_split:
            # For split hands, we bet on each hand
            # Note: bet_amount is already doubled from the double action
            original_bet = bet_amount // 2
            
            # Main hand
            if self.game.last_result == "win":
                amount_to_return += original_bet * 2  # Return bet + winnings
            elif self.game.last_result == "push":
                amount_to_return += original_bet  # Return bet only
            # else loss: nothing returned
            
            # Split hand
            if self.game.split_result == "win":
                amount_to_return += original_bet * 2  # Return bet + winnings
            elif self.game.split_result == "push":
                amount_to_return += original_bet  # Return bet only
            # else loss: nothing returned
        else:
            # Single hand
            if self.game.last_result == "win":
                # Check for blackjack
                if self.game.is_blackjack(self.game.player_hand):
                    # Blackjack pays 3:2 - return bet + 1.5x bet
                    amount_to_return += bet_amount + int(bet_amount * 1.5)
                else:
                    # Normal win pays 1:1 - return bet + equal winnings
                    amount_to_return += bet_amount * 2
            elif self.game.last_result == "push":
                # Push returns bet only
                amount_to_return += bet_amount
            # else loss: nothing returned (bet already taken)
        
        # Add winnings back to balance
        if amount_to_return > 0:
            db.update_balance(player_name, amount_to_return)
        
        # Update stats
        if self.game.is_split:
            # Count each hand separately
            if self.game.last_result:
                db.update_stats(player_name, self.game.last_result)
            if self.game.split_result:
                db.update_stats(player_name, self.game.split_result)
        else:
            if self.game.last_result:
                db.update_stats(player_name, self.game.last_result)
        
        self._refresh_stats()

    def _end_round(self):
        """Reset for next round."""
        self.hit_btn.config(state="disabled")
        self.stand_btn.config(state="disabled")
        self.double_btn.config(state="disabled")
        self.split_btn.config(state="disabled")
        self.deal_btn.config(state="normal")
        
        # Reset game to idle state
        self.game = None
        
        # Clear bet
        self.current_bet = 0
        self.current_bet_var.set("$0")
        
        # Check if player is broke
        player_name = self.player_name_var.get().strip()
        balance = db.get_balance(player_name)
        if balance < 2:
            result = messagebox.askyesno(
                "Game Over", 
                f"You're out of money! {player_name} is broke.\n\nWould you like to restart with $500?"
            )
    def _display_cards(self, hand, container_widget, show_back=False):
        """Display cards as images in the given container widget"""
        # Clear existing cards
        for widget in container_widget.winfo_children():
            widget.destroy()
        
        # Display each card
        for i, card in enumerate(hand):
            # Check if this is the second card (index 1) and we should show the back
            if show_back and i == 1:
                # Show card back for hole card
                if self.card_back_image:
                    label = tk.Label(container_widget, image=self.card_back_image, bg=container_widget.cget("bg"))
                    label.image = self.card_back_image
                    label.pack(side="left", padx=2)
            else:
                # Show card face
                card_key = f"{card.rank}{card.suit}"
                if card_key in self.card_images:
                    label = tk.Label(container_widget, image=self.card_images[card_key], bg=container_widget.cget("bg"))
                    label.image = self.card_images[card_key]
                    label.pack(side="left", padx=2)

    def _update_display(self):
        """Update all card and total displays."""
        if not self.game:
            return
        
        # Update player main hand
        if self.player_cards_frame and hasattr(self.game, 'player_hand'):
            self._display_cards(self.game.player_hand, self.player_cards_frame)
            self.player_total_var.set(hand_value_display(self.game.player_hand))
        
        # Update split hand if exists
        if self.game.is_split and self.split_cards_frame:
            self._display_cards(self.game.split_hand, self.split_cards_frame)
            self.split_total_var.set(hand_value_display(self.game.split_hand))
        
        # Update dealer cards (hide hole card during player turn)
        if self.dealer_cards_frame and hasattr(self.game, 'dealer_hand'):
            show_back = self.game.state == "player"
            self._display_cards(self.game.dealer_hand, self.dealer_cards_frame, show_back=show_back)
            
            if show_back:
                self.dealer_total_var.set(str(hand_value([self.game.dealer_hand[0]])))
            else:
                self.dealer_total_var.set(str(hand_value(self.game.dealer_hand)))

    def _restart_game(self):
        """Reset the current player's stats and balance to starting values."""
        player_name = self.player_name_var.get().strip()
        if not player_name:
            messagebox.showerror("Error", "Please enter a player name first.")
            return
        
        # Confirm restart
        confirm = messagebox.askyesno(
            "Confirm Restart",
            f"Are you sure you want to restart {player_name}?\n\nThis will reset:\n• Balance to $500\n• Wins, Losses, and Pushes to 0\n\nThis action cannot be undone."
        )
        
        if confirm:
            db.reset_player(player_name)
            self._refresh_stats()
            
            # Clear current game and bet
            self.game = None
            self.current_bet = 0
            self.current_bet_var.set("$0")
            
            # Clear displays
            if self.player_cards_frame:
                for widget in self.player_cards_frame.winfo_children():
                    widget.destroy()
            if self.dealer_cards_frame:
                for widget in self.dealer_cards_frame.winfo_children():
                    widget.destroy()
            if self.split_cards_frame:
                for widget in self.split_cards_frame.winfo_children():
                    widget.destroy()
            self.player_total_var.set("")
            self.dealer_total_var.set("")
            self.split_total_var.set("")
            self.status_var.set("Game Restarted! Good luck!")
            
            # Hide split frame
            self.split_frame.pack_forget()
            
            # Reset buttons
            self.deal_btn.config(state="normal")
            self.hit_btn.config(state="disabled")
            self.stand_btn.config(state="disabled")
            self.double_btn.config(state="disabled")
            self.split_btn.config(state="disabled")
            
            messagebox.showinfo("Restart Complete", f"{player_name} has been reset!\n\nStarting balance: $500")
    
    def _refresh_stats(self):
        """Load and display player statistics."""
        player_name = self.player_name_var.get().strip()
        if not player_name:
            self.stats_var.set("No stats available")
            self.balance_var.set("$0")
            messagebox.showwarning("No Player", "Please enter a player name first!")
            return
        
        stats = db.get_stats(player_name)
        if stats:
            wins, losses, pushes, balance = stats
            self.balance_var.set(f"${balance}")
            total = wins + losses + pushes
            win_pct = (wins / total * 100) if total > 0 else 0
            self.stats_var.set(
                f"{player_name} - W: {wins} | L: {losses} | P: {pushes} | Win Rate: {win_pct:.1f}%"
            )
            self.status_var.set(f"Loaded stats for {player_name}")
        else:
            self.balance_var.set("$500")
            self.stats_var.set(f"{player_name}: New player - Starting balance $500")
            self.status_var.set(f"Welcome {player_name}! Starting with $500")
