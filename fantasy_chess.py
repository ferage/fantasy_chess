import pygame
import sys
import math

# Pygame initialization
pygame.init()

# Constants
FONT = pygame.font.SysFont("Segoe UI Emoji", 24)  # Arial betűtípus, 24-es méret
WINDOW_WIDTH = 850
WINDOW_HEIGHT = 850
BOARD_SIZE = 8
SQUARE_SIZE = 700 // BOARD_SIZE
MARGIN = 50
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
GREEN = (0, 255, 0)
LIGHT_GREEN = (144, 238, 144)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
DARK_BLUE = (70, 130, 180)  # Például acélkék szín
LIGHT_BLUE = (135, 206, 250)  # Például világoskék szín
DARK_GRAY = (105, 105, 105)
EXTRA_DARK_GRAY = (50, 50, 50)
LIGHT_GRAY = (169, 169, 169)
BEIGE = (255, 250, 240)  # Vajszín
SOFT_GREEN = (200, 230, 200)  # Enyhe halványzöld

CENTER_BLUE = [(3, 3), (3, 4), (4, 3), (4, 4)] # kék mezők
BLACK_GRAY = [(0, 0), (0, 1), (0, 2), (0, 5), (0, 6), (0, 7), (1, 0), (1, 7)]  # Fekete szürke mezők
WHITE_GRAY = [(6, 0), (6, 7), (7, 0), (7, 1), (7, 2), (7, 5), (7, 6), (7, 7)]  # Fehér szürke mezők

COLOR_MAP = {
    "white": (139, 69, 19),  # Barna (alsó bábuk, fehér logika)
    "black": (50, 50, 50)    # Sötétszürke (felső bábuk, fekete logika)
}

RGB_TO_LOGICAL_COLOR = {
    (139, 69, 19): "white",  # Barna → Fehér logika (alsó bábuk)
    (50, 50, 50): "black" # Szürke → Fekete logika (felső bábuk)
}

# Special appearance settings for spells
SPELL_APPEARANCE = {
    "freeze": {"shape": "square", "color": (0, 0, 255)},   # Freeze: Kék nagykocka
    "poison": {"shape": "square", "color": (0, 255, 0)},   # Poison: Zöld nagykocka
    "firewall": {"shape": "square", "color": (255, 0, 0)}, # Firewall: Piros nagykocka
    "skinchanger": {"shape": "circle", "color": (255, 0, 0)}, # Skinchanger: Piros nagykör
    "shield": {"shape": "circle", "color": (0, 255, 0)},   # Shield: Zöld nagykör
    "thunder": {"shape": "circle", "color": (0, 0, 255)},  # Thunder: Kék nagykör
    "haste": {"shape": "square", "color": (255, 255, 255)},# Haste: Fehér nagykocka
    "dispel": {"shape": "circle", "color": (255, 255, 255)}# Dispel: Fehér nagykör
}

SPELLS = [
    {"id": "freeze", "emoji": "❄️", "name": "Freeze", "position": (0, 0)},
    {"id": "poison", "emoji": "🧪", "name": "Poison", "position": (1, 0)},
    {"id": "firewall", "emoji": "🔥", "name": "Firewall", "position": (2, 0)},
    {"id": "skinchanger", "emoji": "🐾", "name": "Skinchanger", "position": (5, 0)},
    {"id": "shield", "emoji": "🛡️", "name": "Shield", "position": (6, 0)},
    {"id": "thunder", "emoji": "⚡", "name": "Thunder", "position": (7, 0)},
    {"id": "haste", "emoji": "💨", "name": "Haste", "position": (0, 1)},
    {"id": "dispel", "emoji": "☀️", "name": "Dispel", "position": (7, 1)}
]

PIECE_EMOJIS = {
    "mage": {"white": "🧙‍♂️", "black": "🧙‍♀️"},          # Király / Varázsló
    "hobbit": {"white": "👦", "black": "🧑🏿"},          # Gyalog / Hobbit
    "ent": {"white": "🌳", "black": "🌲"},               # Királynő / Ent
    "cavalier": {"white": "🐴", "black": "🐗"},          # Ló / Vaddisznó
    "knight": {"white": "⚔️", "black": "🗡️"},          # Bástya / Lovag
    "ranger": {"white": "🧝‍♂️", "black": "🧝🏿‍♀️"},     # Futó / Íjász
    "warrior": {"white": "⚒️", "black": "⛏️"},          # Törpharcos / Warrior
    "beast": {"white": "🐻", "black": "🐺"}             # Fenevad
}

# Window setup
WINDOW = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("8x8 Board Game with Bonus Management")

# Player setup
PLAYERS = [
    {
        "name": "Király1",
        "color": (139, 69, 19),  # Fehér játékos barna egységekkel
        "pieces": [
            {"type": "mage", "pos": (4, 7)},        # d8 Király
            {"type": "hobbit", "pos": (3, 7)},      # e8 Gyalog
            {"type": "ent", "pos": (2, 6)},         # c7 Királynő
            {"type": "cavalier", "pos": (3, 6)},    # d7 Ló
            {"type": "knight", "pos": (4, 6)},      # e7 Bástya
            {"type": "ranger", "pos": (5, 6)}       # f7 Futó
        ],
        "reserves": [
            {"type": "warrior"},    # Nem visszaalakítható bábuk
            {"type": "beast"}
        ],
        "time": 10,
        "bonusPoints": 0,
        "bonus_buttons": [10, 20, 30],
        "used_bonus": False
    },
    {
        "name": "Király2",
        "color": (50, 50, 50),  # Fekete játékos sötétszürke egységekkel
        "pieces": [
            {"type": "mage", "pos": (3, 0)},        # d1 Király
            {"type": "hobbit", "pos": (4, 0)},      # e1 Gyalog
            {"type": "ranger", "pos": (2, 1)},      # c2 Futó
            {"type": "knight", "pos": (3, 1)},      # d2 Bástya
            {"type": "cavalier", "pos": (4, 1)},    # e2 Ló
            {"type": "ent", "pos": (5, 1)}          # f2 Királynő
        ],
        "reserves": [
            {"type": "warrior"},
            {"type": "beast"}
        ],
        "time": 10,
        "bonusPoints": 0,
        "bonus_buttons": [10, 20, 30],
        "used_bonus": False
    }
]

# Game State
current_player = 0
selected_square = None
running = True
clock = pygame.time.Clock()

def mirror_position(position):
    row, col = position
    return (row, 7 - col)  # Vízszintes tükrözés

def draw_board():
    """Draws the board, with central blue squares."""
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            x = MARGIN + col * SQUARE_SIZE
            y = MARGIN + row * SQUARE_SIZE + 25

            # Default checkerboard colors (white and gray tiles)
            color = BEIGE if (row + col) % 2 == 0 else SOFT_GREEN

            # Adding central blue tiles
            if (row, col) in CENTER_BLUE:
                color = DARK_BLUE if (row + col) % 2 == 0 else LIGHT_BLUE  # Center blue regions

            # Adding central black-gray tiles
            if (row, col) in BLACK_GRAY:
                color = DARK_GRAY if (row + col) % 2 == 0 else LIGHT_GRAY  # Center black-gray

            # Adding central white-gray tiles
            if (row, col) in WHITE_GRAY:
                color = DARK_GRAY if (row + col) % 2 == 0 else LIGHT_GRAY  # Center white-gray

            # Draw the board tile
            pygame.draw.rect(WINDOW, color, pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE))

    # Draw player pieces
    for player in PLAYERS:
        for piece in player["pieces"]:
            piece_x = MARGIN + piece["pos"][0] * SQUARE_SIZE + SQUARE_SIZE // 2
            piece_y = MARGIN + piece["pos"][1] * SQUARE_SIZE + SQUARE_SIZE // 2 + 25
            draw_piece(piece_x, piece_y, piece["type"], player["color"])

def draw_timers_and_buttons():
    """Draws the timers and bonus buttons for both players."""
    for i, player in enumerate(PLAYERS):
        y_offset = 20 if i == 1 else WINDOW_HEIGHT - 50
        timer_text = pygame.font.Font(None, 50).render(f"T: {math.ceil(player['time'])}", True, RED if player["time"] <= 3 else BLACK)
        name_text = pygame.font.Font(None, 50).render(player["name"], True, BLACK)
        bonus_text = pygame.font.Font(None, 40).render(f"B: {player['bonusPoints']}", True, BLACK)

        WINDOW.blit(name_text, (50, y_offset))
        WINDOW.blit(timer_text, (WINDOW_WIDTH - 250, y_offset))
        WINDOW.blit(bonus_text, (250, y_offset))

        for j, bonus in enumerate(player["bonus_buttons"]):
            button_x = WINDOW_WIDTH // 2 - 100 + j * 70
            button_y = y_offset
            color = LIGHT_GREEN if bonus > 0 else GRAY
            pygame.draw.rect(WINDOW, color, pygame.Rect(button_x, button_y, 60, 30))
            button_text = pygame.font.Font(None, 36).render(f"+{bonus}", True, BLACK)
            WINDOW.blit(button_text, (button_x + 10, button_y + 5))

def draw_piece(x, y, piece_type, color):
    """Rajzol egy adott típusú bábút geometriai alakzattal és emojival."""

    # RGB szín átalakítása logikai színre (fehér vagy fekete)
    logical_color = RGB_TO_LOGICAL_COLOR.get(color, "unknown")

    size = SQUARE_SIZE // 3  # Méret az aktuális négyzethez viszonyítva

    # **Geometriai formák kirajzolása** (hátul marad az emoji alatt)
    if piece_type == "mage":  # Király
        pygame.draw.polygon(WINDOW, color, [
            (x, y - size), (x + size, y + size), (x - size, y + size)
        ], 0)  # Háromszög
    elif piece_type == "hobbit":  # Gyalog
        pygame.draw.circle(WINDOW, color, (x, y), size)  # Kör
    elif piece_type == "ent":  # Királynő
        points = [
            (x + size * math.cos(2 * math.pi * i / 5 - math.pi / 2),
             y + size * math.sin(2 * math.pi * i / 5 - math.pi / 2)) for i in range(5)
        ]
        pygame.draw.polygon(WINDOW, color, points, 0)  # Ötszög
    elif piece_type == "cavalier":  # Ló
        pygame.draw.polygon(WINDOW, color, [
            (x, y - size), (x + size, y), (x, y + size), (x - size, y)
        ], 0)  # Rombusz
    elif piece_type == "knight":  # Bástya
        pygame.draw.rect(WINDOW, color, (x - size // 2, y - size, size, size * 2))  # Téglalap
    elif piece_type == "ranger":  # Futó
        pygame.draw.polygon(WINDOW, color, [
            (x, y - size),      # Felső csúcs
            (x + size * 0.6, y),  # Jobb csúcs
            (x, y + size),      # Alsó csúcs
            (x - size * 0.6, y)   # Bal csúcs
        ], 0)  # Háromszög
    elif piece_type == "warrior":  # Harcos
        pygame.draw.rect(WINDOW, color, (x - size, y - size, size * 2, size * 2))  # Négyzet
    elif piece_type == "beast":  # Fenevad
        points = [
            (x + size * math.cos(2 * math.pi * i / 8 - math.pi / 2),
             y + size * math.sin(2 * math.pi * i / 8 - math.pi / 2)) for i in range(8)
        ]
        pygame.draw.polygon(WINDOW, color, points, 0)  # Nyolcszög

    # **Emoji kirajzolása** (alakzat fölé, átlátszó háttérrel)
    emoji = PIECE_EMOJIS.get(piece_type, {}).get(logical_color, "❓")  # Emoji lekérdezése
    font_color = BLACK if logical_color == "white" else WHITE  # Emoji színe az ellenkező szín
    emoji_surface = FONT.render(emoji, True, font_color)  # Emojik renderelése
    emoji_rect = emoji_surface.get_rect(center=(x, y))  # Középre igazítás
    WINDOW.blit(emoji_surface, emoji_rect)  # Rajzolás a felületre az alakzat tetejére

def draw_spell_cell(position, spell_id):
    """Egyedi varázslat ikon és háttér kirajzolása."""

    # Keresd ki a megfelelő varázslatot az SPELLS listából az id alapján
    spell_data = next((spell for spell in SPELLS if spell["id"] == spell_id), None)

    # Ha a varázslat nem található, jelezd és hagyd ki
    if not spell_data:
        print(f"Hiba: Varázslat nem található az ID alapján: {spell_id}")
        return

    # Az emoji és a név kinézete az adatok alapján
    emoji = spell_data["emoji"]

    col, row = position
    x = MARGIN + col * SQUARE_SIZE
    y = MARGIN + row * SQUARE_SIZE + 25

    # Meghatározzuk a háttér kinézetét (alak, szín)
    appearance = SPELL_APPEARANCE[spell_id]
    color = appearance["color"]
    shape = appearance["shape"]

    # Hátteret rajzolunk
    if shape == "square":
        pygame.draw.rect(WINDOW, color, pygame.Rect(x + 10, y + 10, SQUARE_SIZE - 20, SQUARE_SIZE - 20))
    elif shape == "circle":
        pygame.draw.circle(WINDOW, color, (x + SQUARE_SIZE // 2, y + SQUARE_SIZE // 2), SQUARE_SIZE // 2 - 10)

    # Emoji rajzolása a pozícióhoz
    icon_surface = FONT.render(emoji, True, BLACK)
    WINDOW.blit(icon_surface, (x + 5, y + 5))

def draw_spells():
    """Kirajzolja mind a fekete, mind a fehér játékos varázslatait a táblára."""
    for spell in SPELLS:
        # Fekete oldal rajzolása (alap pozíciók szerint)
        draw_spell_cell(spell["position"], spell["id"])

        # Fehér oldal rajzolása (tükörkép pozíciók)
        mirrored_position = mirror_position(spell["position"])
        draw_spell_cell(mirrored_position, spell["id"])

def is_valid_move(player_pos, target_pos):
    """Checks if the move is valid."""
    px, py = player_pos
    tx, ty = target_pos
    return abs(px - tx) <= 1 and abs(py - ty) <= 1

def handle_click(x, y):
    global selected_square, current_player
    col = (x - MARGIN) // SQUARE_SIZE
    row = (y - MARGIN - 100) // SQUARE_SIZE

    if handle_bonus_button_click(x, y):
        return

    if 0 <= col < BOARD_SIZE and 0 <= row < BOARD_SIZE:
        if selected_square:
            if is_valid_move(PLAYERS[current_player]["pos"], (col, row)):
                remaining_time = PLAYERS[current_player]["time"]
                if remaining_time > 0:
                    bonus_points = math.floor(remaining_time * 0.5)
                    PLAYERS[current_player]["bonusPoints"] += bonus_points
                    reactivate_bonus(PLAYERS[current_player])

                PLAYERS[current_player]["pos"] = (col, row)
                PLAYERS[current_player]["time"] = 10
                PLAYERS[current_player]["used_bonus"] = False
                selected_square = None
                current_player = 1 - current_player
            else:
                selected_square = None
        elif (col, row) == PLAYERS[current_player]["pos"]:
            selected_square = (col, row)

def handle_bonus_button_click(x, y):
    global current_player
    y_offset = 20 if current_player == 1 else WINDOW_HEIGHT - 50
    for j, bonus in enumerate(PLAYERS[current_player]["bonus_buttons"]):
        button_x = WINDOW_WIDTH // 2 - 100 + j * 70
        button_y = y_offset + 40
        button_rect = pygame.Rect(button_x, button_y, 60, 30)
        if bonus > 0 and button_rect.collidepoint(x, y) and not PLAYERS[current_player]["used_bonus"]:
            PLAYERS[current_player]["time"] += bonus
            PLAYERS[current_player]["bonus_buttons"][j] = 0
            PLAYERS[current_player]["used_bonus"] = True
            return True
    return False

def reactivate_bonus(player):
    """Reactivates the smallest inactive bonus if the bonus points are sufficient."""
    for i, bonus in sorted(enumerate(player["bonus_buttons"]), key=lambda x: x[1]):
        if bonus == 0:
            cost = [10, 20, 30][i]
            if player["bonusPoints"] >= cost:
                player["bonusPoints"] -= cost
                player["bonus_buttons"][i] = cost
                break

def handle_time_expiry():
    global current_player
    player = PLAYERS[current_player]

    if player["used_bonus"]:
        player["time"] = 10
        player["used_bonus"] = False
        current_player = 1 - current_player
    else:
        for i, bonus in enumerate(player["bonus_buttons"]):
            if bonus > 0:
                player["time"] += bonus
                player["bonus_buttons"][i] = 0
                player["used_bonus"] = True
                break
        else:
            player["time"] = 10
            player["used_bonus"] = False
            current_player = 1 - current_player

while running:
    elapsed = clock.tick(30) / 1000
    WINDOW.fill(WHITE)
    draw_board()
    draw_spells()
    draw_timers_and_buttons()

    PLAYERS[current_player]["time"] -= elapsed
    if PLAYERS[current_player]["time"] <= 0:
        handle_time_expiry()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            handle_click(*event.pos)
    
    pygame.display.flip()

pygame.quit()
sys.exit()

