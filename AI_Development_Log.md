# Blackjack Game - AI Development Chat Log

## Project Overview
A fully-functional Blackjack game built in Python with Tkinter GUI, featuring betting, player statistics, database persistence, and complete casino rules including insurance, splitting, doubling down, and blackjack detection.

---

## Development Session Timeline

### Session 1: Initial Setup & Core Features

#### 1. **Insurance Feature Implementation**
- **Request:** Add insurance betting when dealer shows Ace
- **Implementation:**
  - Added `should_offer_insurance()` method to check if dealer's up card is Ace
  - Created insurance dialog in GUI with YES/NO buttons
  - Insurance bet limited to half of main bet
  - Pays 2:1 if dealer has blackjack
  - Integrated insurance resolution into game flow

#### 2. **Blackjack vs 21 Rule Fix**
- **Request:** "If the player has blackjack and the dealer reaches 21 using more than two cards, the player wins"
- **Implementation:**
  - Modified `is_blackjack()` to check for exactly 2 cards AND value of 21
  - Updated `_determine_winner()` to compare blackjack status before values
  - Player blackjack (2 cards) now correctly beats dealer 21 (3+ cards)

#### 3. **Restart Button with Stats Reset**
- **Request:** Add restart button that resets player statistics
- **Implementation:**
  - Created `reset_player()` function in db.py
  - Added Restart button to GUI
  - Resets wins, losses, pushes back to 0
  - Resets balance to starting amount ($500)
  - Auto-prompts restart when player goes broke

#### 4. **UI Improvements - Button Layout**
- **Request:** Move re-bet button under deal button
- **Implementation:**
  - Reorganized button grid layout
  - Re-bet button positioned directly below Deal button
  - Maintained same width and styling for consistency

### Session 2: Chip Values & Visual Improvements

#### 5. **Chip Denomination Updates**
- **Request:** Replace $20 chip with $25 and add $500 chip
- **Implementation:**
  - Updated chip values: $2, $5, $25, $50, $100, $500
  - Color-coded chips:
    - Light Green: $2
    - Sky Blue: $5
    - Gold: $25
    - Tomato Red: $50
    - Deep Pink: $100
    - Medium Purple: $500

#### 6. **Button Readability Enhancement**
- **Request:** "I still can't read the buttons"
- **Implementation:**
  - Changed ALL buttons to black text on bright backgrounds
  - Action buttons updated with vibrant colors:
    - Deal/Re-Bet: Deep Sky Blue
    - Hit: Lime Green
    - Stand: Tomato Red
    - Double: Orange
    - Split: Orchid Purple

### Session 3: Animation & Timing

#### 7. **Dealer Card Animation**
- **Request:** "Make it a 3 second lag for the dealer's cards to populate one at a time"
- **Implementation:**
  - Split dealer reveal into two phases:
    - Phase 1: Reveal hole card (3s delay)
    - Phase 2: Draw additional cards one at a time with 3s delays
  - Created `_dealer_reveal_hole_card()` method
  - Updated `_dealer_play_animation()` with 3-second delays

#### 8. **End-of-Round Delay Removal**
- **Request:** "There's a delay after I win or lose that I don't want"
- **Implementation:**
  - Removed 500ms delay in `_dealer_play_animation()`
  - Changed `self.after(500, self._finish_round)` to immediate `self._finish_round()`
  - Results now display instantly after dealer finishes

### Session 4: Bug Fixes

#### 9. **Double Down Balance Check Fix**
- **Request:** "Why did I bet 300 and I had 300 left in my balance did it not let me double my 10"
- **Problem:** Button enable check required 2x the bet, but bet was already deducted
- **Implementation:**
  - Fixed `_enable_action_buttons()` at lines 348 and 353
  - Changed from `balance >= self.game.current_bet * 2`
  - To: `balance >= self.game.current_bet`
  - Now only checks for the additional amount needed

### Session 5: Split Hand Improvements

#### 10. **Automatic Second Card on Split**
- **Request:** "When I split automatically give the second card for each hand"
- **Implementation:**
  - Modified `player_split()` in game.py
  - Automatically deals second card to both hands immediately after split
  - Updated GUI to show both complete hands right away

#### 11. **Split Hand Positioning**
- **Request:** "Put the second hand underneath the first card so it's easy to see"
- **Implementation:**
  - Updated `_on_split()` method to find player frame
  - Uses `.pack(fill="x", pady=5, after=child)` to position split frame
  - Split hand now appears directly below player hand

### Session 6: Gameplay Automation

#### 12. **Auto-Stand on 21**
- **Request:** "When player hits 21 automatically end turn and move onto dealer"
- **Implementation:**
  - Enhanced `_on_hit()` method to check for value == 21
  - If first hand of split reaches 21, moves to split hand
  - If last hand reaches 21, automatically stands and moves to dealer
  - Displays "21! Dealer's turn..." message

### Session 7: Insurance Dialog Styling

#### 13. **Insurance Dialog Visual Update**
- **Request:** "The insurance text and background were white and hard to read"
- **Implementation:**
  - Changed background from #2c3e50 to #1a1a1a (darker)
  - Updated title text to gold (#FFD700)
  - Main text: white, subtitle: gray (#b0b0b0)
  - YES button: bright green (#32CD32) with black text
  - NO button: tomato red (#FF6347) with black text
  - Increased dialog size to 450x220px

#### 14. **Split Hand Blackjack Payout**
- **Request:** "When player splits and gets a blackjack make sure they still get paid out as a natural blackjack"
- **Implementation:**
  - Modified `get_payout()` in game.py
  - Split hands with blackjack now pay 3:2 (same as natural blackjack)
  - Removed restriction that prevented blackjack payout on split hands
  - Both main and split hands can receive blackjack payout

### Session 8: File Cleanup

#### 15. **Unnecessary Files Removal**
- **Request:** "What files do I not need in the project 13 folder"
- **Files Removed:**
  - `__pycache__/` folder (auto-generated Python cache)
  - `gui_part1.tmp` (temporary file)
- **Essential Files Kept:**
  - main.py
  - game.py
  - gui.py
  - models.py
  - db.py
  - blackjack_stats.sqlite (database)

---

## Session 9: Visual Enhancements - Card & Chip Images

### Phase 1: Card Image Implementation

#### 16. **Professional Card Images**
- **Request:** "Is it possible to get actual cards in the game"
- **Implementation:**
  - Created `create_card_images.py` to generate 53 card images using PIL/Pillow
  - Card specifications:
    - Size: 100x140 pixels (displayed at 80x112)
    - White background with black border
    - Rank and suit in top-left and bottom-right corners
    - Large suit symbol in center (48pt font)
    - Red color for hearts/diamonds, black for spades/clubs
  - Modified gui.py to load and display card images:
    - Added `_load_card_images()` method
    - Replaced text card displays with ImageTk.PhotoImage widgets
    - Updated all `_update_display()` calls to use image-based rendering

#### 17. **Card Back Design**
- **Request:** "Add Back Design to the back of the cards" (geometric pattern, not text)
- **Implementation:**
  - Created geometric back design pattern:
    - Navy blue background (25, 25, 112)
    - White border (3px width)
    - White grid pattern (15px spacing)
    - Large blue diamond in center
    - Small blue diamonds in all four corners
    - Blue circle in center
  - Used for dealer's hole card during player turn

#### 18. **Dealer Hole Card Fix**
- **Request:** "The dealer's second card should be face down until I make my decision"
- **Problem:** Card was showing face-up immediately
- **Implementation:**
  - Fixed `_deal_next_card()` to call `finish_dealing()` BEFORE `_update_display()`
  - This ensures game state changes to "player" before rendering
  - Modified `_display_cards()` to check `show_back` parameter correctly
  - Hole card (index 1) now shows back design when `game.state == "player"`

#### 19. **Unicode Suit Symbol Fix**
- **Request:** "The symbols are squares and not the actual suits"
- **Problem:** Helvetica font doesn't support Unicode suit characters
- **Implementation:**
  - Changed from Helvetica.ttc to Arial Unicode.ttf
  - Updated both rank and suit fonts to use Unicode-capable font
  - Suit symbols (♠ ♥ ♦ ♣) now display correctly

### Phase 2: Poker Chip Images

#### 20. **Poker Chip Image Generation**
- **Request:** "Can we start generating chips for the money amount. I want poker chips instead of just showing money"
- **Implementation:**
  - Created `create_chip_images.py` to generate 5 poker chip images
  - Chip specifications:
    - Size: 60x60 pixels (displayed at 50x50)
    - Circular design with edge marks (like real chips)
    - Denominations and colors:
      - $1: White chip (255, 255, 255)
      - $5: Red chip (255, 0, 0)
      - $25: Green chip (0, 128, 0)
      - $100: Black chip (0, 0, 0)
      - $500: Purple chip (128, 0, 128)
    - Features:
      - Outer circle with colored fill
      - Inner circle outline
      - Edge marks at 30-degree intervals
      - Dollar value text in center (with shadow)
  - Modified gui.py betting interface:
    - Added `_load_chip_images()` method
    - Replaced text chip buttons with image buttons
    - Used chip values: $5, $25, $100, $500
    - Buttons display actual poker chip images

### Phase 3: Display Enhancements

#### 21. **Dual Ace Value Display**
- **Request:** "When the player has an ace and a card put both numbers. So if the player has an ace and an 8, show the display as 9/19"
- **Implementation:**
  - Created `hand_value_display()` function in models.py
  - Logic:
    - Shows single value if no Ace
    - Shows "low/high" (e.g., 9/19) when Ace creates two valid values
    - Shows only "21" for blackjack (no 11/21)
    - Shows only "21" when hitting to exactly 21
    - Shows low value only when high value would bust
  - Updated gui.py to use `hand_value_display()` instead of `hand_value()`
  - Applied to player hand, split hand, and dealer hand totals

#### 22. **Load Stats Feedback**
- **Request:** "Nothing happens when I click load stats"
- **Implementation:**
  - Added status bar updates when loading stats
  - Shows "Loaded stats for [name]" for existing players
  - Shows "Welcome [name]! Starting with $500" for new players
  - Added warning dialog if no player name entered
  - Improved visual feedback for button functionality

---

## Final Project Structure

```
Project 13 Final Project/
├── main.py                      # Entry point - launches application
├── gui.py                       # Tkinter GUI with image support (956 lines)
├── game.py                      # Game logic and rules (316 lines)
├── models.py                    # Card class and display helpers
├── db.py                        # SQLite database management
├── create_card_images.py        # Card image generator (PIL)
├── create_chip_images.py        # Poker chip image generator (PIL)
├── blackjack_stats.sqlite       # Player statistics database
├── cards/                       # 53 card images (52 + back)
│   ├── A♠.png through K♣.png   # All 52 playing cards
│   └── back.png                 # Geometric back design
└── chips/                       # 5 poker chip images
    ├── 1.png, 5.png, 25.png
    ├── 100.png, 500.png
```

---

## Key Features Implemented

### Core Gameplay
- ✅ Hit, Stand, Double Down, Split
- ✅ Blackjack detection (2 cards = 21)
- ✅ Automatic stand when hitting 21
- ✅ Insurance when dealer shows Ace
- ✅ Proper Ace handling (1 or 11)
- ✅ **Dual Ace value display (e.g., 9/19)**

### Betting System
- ✅ **Poker chip images: $5, $25, $100, $500**
- ✅ Minimum bet: $5 (updated from $2)
- ✅ Balance validation before bets
- ✅ Blackjack pays 3:2 (including split hands)
- ✅ Regular wins pay 1:1
- ✅ Insurance pays 2:1

### User Interface
- ✅ **Professional card images with suit symbols**
- ✅ **Geometric back design for hole card**
- ✅ **Poker chip betting buttons (images)**
- ✅ Readable action buttons (black text on bright colors)
- ✅ Card dealing animations (0.5s delays)
- ✅ Dealer card reveal animation (3s delays)
- ✅ Split hand positioned below main hand
- ✅ Styled insurance dialog
- ✅ **Smart Ace value display (shows both when applicable)**

### Database & Stats
- ✅ Player statistics (wins/losses/pushes)
- ✅ Balance tracking across sessions
- ✅ Win rate calculation
- ✅ Restart function to reset stats
- ✅ **Visual feedback on stats loading**

### Game Rules
- ✅ Player blackjack beats dealer 21 (3+ cards)
- ✅ Dealer must hit until 17
- ✅ Split hands get blackjack payout
- ✅ Proper push/win/loss determination
- ✅ **Hole card hidden during player turn**

---

## Technical Highlights

### Architecture
- **Separation of Concerns:** GUI, game logic, and data persistence in separate files
- **Object-Oriented Design:** Card class, BlackjackGame class
- **Event-Driven UI:** Tkinter button callbacks and animations
- **Database Integration:** SQLite3 for persistent storage
- **Image Generation:** PIL/Pillow for creating card and chip graphics

### Code Quality
- Comprehensive docstrings
- Clear variable naming
- Modular function design
- Error handling for edge cases
- **Production-ready code (debug prints removed)**

### Animations & UX
- Smooth card dealing sequences
- Delayed dealer reveals for suspense
- Instant feedback after rounds
- Auto-progression when player hits 21
- **Professional card and chip images**
- **Geometric card back design**

### Image Processing
- **PIL/Pillow Integration:** Card and chip image generation
- **Custom Graphics:** Hand-drawn poker chips with edge details
- **Unicode Support:** Proper suit symbols (♠ ♥ ♦ ♣)
- **Dynamic Resizing:** Images scaled for optimal display
- **Asset Management:** Organized cards/ and chips/ directories

---

## Testing Scenarios Covered

1. **Basic Gameplay:** Deal, hit, stand, win/lose/push
2. **Blackjack Detection:** 2-card 21 vs 3+ card 21
3. **Split Functionality:** Pair splitting with automatic second cards
4. **Double Down:** With sufficient balance validation
5. **Insurance:** Dealer Ace insurance with 2:1 payout
6. **Balance Management:** Bet deduction, payout calculation, broke detection
7. **Edge Cases:** Hitting 21, busting, dealer blackjack, split blackjacks
8. **Visual Display:** Card images, chip images, hole card back design
9. **Ace Values:** Dual display (9/19), single for blackjack (21)
10. **User Feedback:** Load stats confirmation, status updates

---

## Professor Notes

This project demonstrates:
- **Full-stack development:** Frontend (GUI) + Backend (game logic) + Database + Asset Generation
- **AI-assisted development:** Iterative improvements based on user feedback
- **Problem-solving:** Bug fixes (balance checks, animation timing, image display)
- **User experience design:** Readability improvements, animations, intuitive layout, professional graphics
- **Software architecture:** Clean separation between UI and business logic
- **Graphics Programming:** Custom image generation using PIL/Pillow
- **Asset Pipeline:** Card and chip image creation, loading, and rendering
- **Advanced Python:** Image processing, Unicode handling, GUI integration

Total development involved 22+ iterations with continuous refinement and feature additions.

**Visual Enhancements:**
- 53 custom-generated card images with proper suit symbols
- 5 poker chip images with realistic casino styling
- Geometric back design for dealer hole card
- Smart Ace value display (9/19 format)
- Professional UI with image-based betting

---

## Dependencies
- Python 3.11+
- tkinter (built-in)
- sqlite3 (built-in)
- **Pillow (PIL) 10.0+** - Image generation and processing

## How to Run
```bash
cd "/Users/masonb/Coding /Info Systems Class/Project 13 Final Project "
python3.11 main.py
```

## Asset Generation (if needed)
```bash
# Generate card images
python3.11 create_card_images.py

# Generate chip images  
python3.11 create_chip_images.py
```

---

*Development completed using AI assistance (Claude/GitHub Copilot) with iterative feedback and testing.*
*Image assets generated using PIL/Pillow library with custom design specifications.*
