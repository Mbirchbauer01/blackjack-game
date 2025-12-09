#!/usr/bin/env python3
"""
Poker Chip Image Generator
Creates poker chip images for different denominations
"""

from PIL import Image, ImageDraw, ImageFont
import os

# Create chips directory
if not os.path.exists('chips'):
    os.makedirs('chips')

# Chip dimensions
CHIP_SIZE = 60

# Chip colors and values
CHIPS = [
    (1, (255, 255, 255), (0, 0, 0), "White"),      # $1 - White
    (5, (255, 0, 0), (255, 255, 255), "Red"),      # $5 - Red
    (25, (0, 128, 0), (255, 255, 255), "Green"),   # $25 - Green
    (100, (0, 0, 0), (255, 255, 255), "Black"),    # $100 - Black
    (500, (128, 0, 128), (255, 255, 255), "Purple") # $500 - Purple
]

def create_chip(value, color, text_color, name):
    """Create a poker chip image"""
    img = Image.new('RGB', (CHIP_SIZE, CHIP_SIZE), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # Draw outer circle (chip body)
    draw.ellipse([0, 0, CHIP_SIZE-1, CHIP_SIZE-1], fill=color, outline=(50, 50, 50), width=2)
    
    # Draw inner circle
    inner_margin = 8
    draw.ellipse([inner_margin, inner_margin, CHIP_SIZE-inner_margin-1, CHIP_SIZE-inner_margin-1], 
                 outline=text_color, width=2)
    
    # Draw edge marks (like real poker chips)
    for angle in range(0, 360, 30):
        import math
        rad = math.radians(angle)
        x1 = CHIP_SIZE//2 + int((CHIP_SIZE//2 - 4) * math.cos(rad))
        y1 = CHIP_SIZE//2 + int((CHIP_SIZE//2 - 4) * math.sin(rad))
        x2 = CHIP_SIZE//2 + int((CHIP_SIZE//2 - 1) * math.cos(rad))
        y2 = CHIP_SIZE//2 + int((CHIP_SIZE//2 - 1) * math.sin(rad))
        draw.line([(x1, y1), (x2, y2)], fill=text_color, width=2)
    
    # Add denomination text
    try:
        font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 18)
    except:
        font = ImageFont.load_default()
    
    text = f"${value}"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    text_x = (CHIP_SIZE - text_width) // 2
    text_y = (CHIP_SIZE - text_height) // 2 - 2
    
    # Draw text with shadow for better visibility
    draw.text((text_x+1, text_y+1), text, fill=(0, 0, 0), font=font)
    draw.text((text_x, text_y), text, fill=text_color, font=font)
    
    # Save the image
    filename = f'chips/{value}.png'
    img.save(filename)
    print(f'Created {filename} ({name})')

# Generate all chips
print("Generating poker chip images...")
for value, color, text_color, name in CHIPS:
    create_chip(value, color, text_color, name)

print(f"\nCreated {len(CHIPS)} poker chip images in 'chips/' directory")
