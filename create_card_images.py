#!/usr/bin/env python3
"""
Card Image Generator
Creates simple card images for the Blackjack game
"""

from PIL import Image, ImageDraw, ImageFont
import os

# Create cards directory
if not os.path.exists('cards'):
    os.makedirs('cards')

# Card dimensions
CARD_WIDTH = 100
CARD_HEIGHT = 140
BORDER = 5

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
CARD_BACK_COLOR = (25, 25, 112)

suits = ['♠', '♥', '♦', '♣']
ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']

def create_card(rank, suit):
    """Create a single card image"""
    # Create image with white background
    img = Image.new('RGB', (CARD_WIDTH, CARD_HEIGHT), WHITE)
    draw = ImageDraw.Draw(img)
    
    # Draw border
    draw.rectangle([0, 0, CARD_WIDTH-1, CARD_HEIGHT-1], outline=BLACK, width=2)
    
    # Determine color
    color = RED if suit in ['♥', '♦'] else BLACK
    
    try:
        # Use fonts that support Unicode suit symbols
        font_small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 20)
        font_suit = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 50)
    except:
        # Fallback to default font
        font_small = ImageFont.load_default()
        font_suit = ImageFont.load_default()
    
    # Draw rank in top-left
    draw.text((10, 5), rank, fill=color, font=font_small)
    
    # Draw large suit symbol in center
    draw.text((CARD_WIDTH//2 - 15, CARD_HEIGHT//2 - 25), suit, fill=color, font=font_suit)
    
    # Draw rank in bottom-right (upside down)
    draw.text((CARD_WIDTH - 30, CARD_HEIGHT - 30), rank, fill=color, font=font_small)
    
    # Draw small suit in top-left (below rank)
    draw.text((10, 28), suit, fill=color, font=font_small)
    
    # Draw small suit in bottom-right (above rank)
    draw.text((CARD_WIDTH - 30, CARD_HEIGHT - 53), suit, fill=color, font=font_small)
    
    # Save the image
    filename = f'cards/{rank}{suit}.png'
    img.save(filename)
    print(f'Created {filename}')

def create_card_back():
    """Create card back image with symmetrical geometric pattern"""
    img = Image.new('RGB', (CARD_WIDTH, CARD_HEIGHT), CARD_BACK_COLOR)
    draw = ImageDraw.Draw(img)
    
    # Draw border
    draw.rectangle([0, 0, CARD_WIDTH-1, CARD_HEIGHT-1], outline=WHITE, width=3)
    
    # Draw grid pattern
    for i in range(10, CARD_WIDTH-10, 15):
        draw.line([(i, 10), (i, CARD_HEIGHT-10)], fill=WHITE, width=1)
    
    for i in range(10, CARD_HEIGHT-10, 15):
        draw.line([(10, i), (CARD_WIDTH-10, i)], fill=WHITE, width=1)
    
    # Draw multiple diamond patterns
    # Large center diamond
    draw.polygon([
        (CARD_WIDTH//2, 25),
        (CARD_WIDTH-25, CARD_HEIGHT//2),
        (CARD_WIDTH//2, CARD_HEIGHT-25),
        (25, CARD_HEIGHT//2)
    ], outline=BLUE, width=3)
    
    # Small diamonds in corners
    diamond_size = 15
    # Top left
    draw.polygon([
        (20, 15),
        (30, 20),
        (20, 25),
        (10, 20)
    ], outline=BLUE, width=2)
    
    # Top right
    draw.polygon([
        (CARD_WIDTH-20, 15),
        (CARD_WIDTH-10, 20),
        (CARD_WIDTH-20, 25),
        (CARD_WIDTH-30, 20)
    ], outline=BLUE, width=2)
    
    # Bottom left
    draw.polygon([
        (20, CARD_HEIGHT-25),
        (30, CARD_HEIGHT-20),
        (20, CARD_HEIGHT-15),
        (10, CARD_HEIGHT-20)
    ], outline=BLUE, width=2)
    
    # Bottom right
    draw.polygon([
        (CARD_WIDTH-20, CARD_HEIGHT-25),
        (CARD_WIDTH-10, CARD_HEIGHT-20),
        (CARD_WIDTH-20, CARD_HEIGHT-15),
        (CARD_WIDTH-30, CARD_HEIGHT-20)
    ], outline=BLUE, width=2)
    
    # Draw circle in center
    center_x = CARD_WIDTH // 2
    center_y = CARD_HEIGHT // 2
    draw.ellipse([center_x-10, center_y-10, center_x+10, center_y+10], outline=BLUE, width=2)
    
    img.save('cards/back.png')
    print('Created cards/back.png')

# Generate all cards
print("Generating card images...")
for suit in suits:
    for rank in ranks:
        create_card(rank, suit)

create_card_back()
print(f"\nCreated {len(suits) * len(ranks) + 1} card images in 'cards/' directory")
