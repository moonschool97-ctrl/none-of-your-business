import cv2
import numpy as np
import os
import pyautogui
import time
import subprocess
import pygetwindow as gw
import psutil

def load_templates(template_dir='templates'):
    templates = {}
    for filename in os.listdir(template_dir):
        if filename.endswith('.png'):
            name = filename[:-4]  # Remove '.png'
            template = cv2.imread(os.path.join(template_dir, filename), cv2.IMREAD_GRAYSCALE)
            templates[name] = template
            print(f"Loaded template: {name} (size: {template.shape})")
    return templates

def match_card(screenshot, templates, threshold=0.8, min_card_width=95):
    gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
    detected_cards = []

    for card_name, template in templates.items():
        if template is None:
            print(f"Template {card_name} is None")
            continue
        w, h = template.shape[::-1]
        print(f"Matching template: {card_name} (size: {w}x{h}) with threshold {threshold}")
        if gray.shape[0] < h or gray.shape[1] < w:
            print(f"Template {card_name} is larger than screenshot, skipping")
            continue
        res = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
        loc = np.where(res >= threshold)

        for pt in zip(*loc[::-1]):
            detected_cards.append((card_name, pt, (pt[0] + w, pt[1] + h), res[pt[1], pt[0]]))

    filtered_cards = []
    for i, (card_name, top_left, bottom_right, score) in enumerate(detected_cards):
        is_new_detection = True
        for existing_card in filtered_cards:
            existing_top_left = existing_card[1]
            distance = np.linalg.norm(np.array(top_left) - np.array(existing_top_left))
            if distance < min_card_width:
                if score > existing_card[3]:
                    filtered_cards.remove(existing_card)
                else:
                    is_new_detection = False
                break
        if is_new_detection:
            filtered_cards.append((card_name, top_left, bottom_right, score))

    return filtered_cards

def get_card_abbreviation(card_name):
    rank, suit = card_name.split('_of_')
    rank_abbreviations = {
        'ace': 'A',
        '2': '2',
        '3': '3',
        '4': '4',
        '5': '5',
        '6': '6',
        '7': '7',
        '8': '8',
        '9': '9',
        '10': '10',
        'jack': 'J',
        'queen': 'Q',
        'king': 'K'
    }
    suit_abbreviations = {
        'clubs': 'c',
        'diamonds': 'd',
        'hearts': 'h',
        'spades': 's'
    }
    return rank_abbreviations.get(rank, rank) + suit_abbreviations.get(suit, suit)

def take_screenshots(board_region, hand_region):
    # Take screenshot of the board region
    board_screenshot = pyautogui.screenshot(region=board_region)
    board_screenshot.save('screenshot.png')

    # Take screenshot of the hand region
    hand_screenshot = pyautogui.screenshot(region=hand_region)
    hand_screenshot.save('screenshot2.png')

def close_existing_app(app_name):
    # Find all windows with the given title and close them
    windows = gw.getWindowsWithTitle(app_name)
    for window in windows:
        window.close()

    # Additionally, ensure no lingering processes are running
    for process in psutil.process_iter(['pid', 'name']):
        if app_name.lower() in process.info['name'].lower():
            psutil.Process(process.info['pid']).terminate()

def remove_duplicates_and_limit(detected_cards, max_count):
    # Use a dictionary to track unique card names and ensure the list doesn't exceed max_count
    unique_cards = {}
    for card in detected_cards:
        card_name = card[0]
        if card_name not in unique_cards:
            unique_cards[card_name] = card

        # Stop if we've reached the maximum count
        if len(unique_cards) == max_count:
            break
    return list(unique_cards.values())

# Define the regions for board and hand screenshots (x, y, width, height)
board_region = (1035 - 20, 353 - 20, 493 + 40, 129 + 40)  # Board screenshot region
hand_region = (1187 - 20, 649 - 20, 186 + 40, 68 + 40)   # Hand screenshot region

# Capture the screenshots
take_screenshots(board_region, hand_region)

# Load the new screenshots for board and hand
screenshot_board_path = 'screenshot.png'  # Board cards
screenshot_hand_path = 'screenshot2.png'  # Hand cards

screenshot_board = cv2.imread(screenshot_board_path)
screenshot_hand = cv2.imread(screenshot_hand_path)

if screenshot_board is None or screenshot_hand is None:
    print("One or both screenshots could not be loaded. Check the file paths.")
else:
    print("Screenshots loaded successfully.")
    templates = load_templates()

    # Detect cards in the board and hand screenshots
    detected_board_cards = match_card(screenshot_board, templates)
    detected_hand_cards = match_card(screenshot_hand, templates)

    # Remove duplicates and limit to the maximum number of cards
    max_board_cards = 5
    max_hand_cards = 2

    filtered_board_cards = remove_duplicates_and_limit(detected_board_cards, max_board_cards)
    filtered_hand_cards = remove_duplicates_and_limit(detected_hand_cards, max_hand_cards)

    # Convert detected card names to abbreviations
    board_cards = [get_card_abbreviation(card[0]) for card in filtered_board_cards]
    hand_cards = [get_card_abbreviation(card[0]) for card in filtered_hand_cards]

    # Print detected cards to the console
    print(f"Detected Board Cards: {', '.join(board_cards)}")
    print(f"Detected Hand Cards: {', '.join(hand_cards)}")

    # Write the detected cards to a text file with spaces instead of commas
    with open('detected_cards.txt', 'w') as f:
        f.write(f"Board: {' '.join(board_cards)}\n")
        f.write(f"Hand: {' '.join(hand_cards)}\n")

    # Read detected card abbreviations from file
    with open('detected_cards.txt', 'r') as f:
        lines = f.readlines()
        board_cards = lines[0].split(':')[1].strip()
        hand_cards = lines[1].split(':')[1].strip()

    # Close any existing instances of the app
    close_existing_app('Hand Odds App')

    # Get the current working directory (where your script and .exe are located)
    current_directory = os.path.dirname(os.path.abspath(__file__))

    # Construct the full path to the .exe file
    exe_path = os.path.join(current_directory, 'OddsGridApp.exe')

    # Launch the OddsGridApp.exe
    subprocess.Popen(exe_path)

    # Wait for the application to open
    time.sleep(0.5)  # Adjust this delay as needed based on the application load time

    # Bring the application window to the foreground
    window = gw.getWindowsWithTitle('Hand Odds App')[0]
    window.activate()
    time.sleep(0.5)  # Brief pause to ensure the window is active

    # Type the detected hand cards into the app, clear field first
    pyautogui.press('tab')
    pyautogui.press('backspace', presses=10)  # Clear the field, adjust the number as needed
    pyautogui.write(hand_cards)

    # Press 'Tab' to move to the next field, then clear it and type the detected board cards
    pyautogui.press('tab')
    pyautogui.press('backspace', presses=10)  # Clear the field, adjust the number as needed
    pyautogui.write(board_cards)
