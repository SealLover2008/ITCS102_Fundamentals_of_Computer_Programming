
# ============================================================
#  SNAKE GAME (pygame)
#  Arrow keys to move. Eat the food, don't hit yourself.
#  Run it:  python snake_game.py   (inside your activated venv)
# ============================================================
import random
import pygame

# ============================================================
#  PART 1: GAME SETTINGS  (safe to change: start here!)
# ============================================================
GAME_TITLE = "Ang Ahas Ni Kulas"
CELL_SIZE = 45          # size of one square, in pixels
GRID_WIDTH = 25          # how many squares across
GRID_HEIGHT = 18         # how many squares down
SPEED = 10                # moves per second: higher = faster snake
START_LENGTH = 5         # how long the snake is at the start
POINTS_PER_FOOD = 2.5     # score for each food eaten
GROW_PER_FOOD = 1 * POINTS_PER_FOOD     # how many squares the snake grows per food
WALLS_KILL = False        # False = snake goes through walls to the other side

HIGHSCORE_FILE = "highscore.txt"

# Colors are (red, green, blue), each from 0 to 255
BACKGROUND_COLOR = (14, 20, 38)
GRID_COLOR = (32, 38, 56)
SNAKE_COLOR = (108, 182, 120)
HEAD_COLOR = (178, 150, 80)
FOOD_COLOR = (102, 10, 80)
TEXT_COLOR = (240, 240, 240)

# Extra colors for the interface
PANEL_COLOR = (25, 32, 52)
ACCENT_COLOR = (178, 150, 80)
MUTED_COLOR = (160, 170, 190)
RED_COLOR = (210, 80, 90)

# ============================================================
#  PART 2: SETUP
# ============================================================
pygame.init()
WIDTH = CELL_SIZE * GRID_WIDTH
HEIGHT = CELL_SIZE * GRID_HEIGHT
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(GAME_TITLE)
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

# Extra fonts for the interface
title_font = pygame.font.Font(None, 64)
score_font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 30)


# ============================================================
#  PART 3: FUNCTIONS
# ============================================================
def new_game():
    """Return a fresh snake, direction, food, score and growth counter."""
    start_x = GRID_WIDTH // 2
    start_y = GRID_HEIGHT // 2
    snake = []
    for i in range(START_LENGTH):
        snake.append((start_x - i, start_y))     # head is snake[0]
    direction = (1, 0)                           # moving right
    food = place_food(snake)
    return snake, direction, food, 0, 0


def place_food(snake):
    """Pick a random empty square for the food."""
    while True:
        spot = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if spot not in snake:
            return spot


def draw_square(position, color):
    """Draw one grid square at (x, y) grid position."""
    x, y = position
    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(screen, color, rect, border_radius=5)


def draw_text(text, y):
    """Draw text centered across the screen at height y."""
    image = font.render(text, True, TEXT_COLOR)
    screen.blit(image, (WIDTH // 2 - image.get_width() // 2, y))


# NEW: Load the saved high score
def load_high_score():
    try:
        with open(HIGHSCORE_FILE, "r") as file:
            return float(file.read())
    except (FileNotFoundError, ValueError):
        return 0


# NEW: Save the high score
def save_high_score(high_score):
    with open(HIGHSCORE_FILE, "w") as file:
        file.write(str(high_score))


# NEW: Better game-over screen
def draw_game_over(score, high_score, new_record):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))

    panel_width = 700
    panel_height = 360
    panel_x = (WIDTH - panel_width) // 2
    panel_y = (HEIGHT - panel_height) // 2

    panel = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
    pygame.draw.rect(screen, PANEL_COLOR, panel, border_radius=20)
    pygame.draw.rect(screen, ACCENT_COLOR, panel, width=3, border_radius=20)

    # Game over title
    title = title_font.render("WEAK", True, RED_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, panel_y + 30))

    # Final score
    score_text = score_font.render("FINAL SCORE", True, MUTED_COLOR)
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, panel_y + 115))

    score_value = score_font.render(str(score), True, TEXT_COLOR)
    screen.blit(score_value, (WIDTH // 2 - score_value.get_width() // 2, panel_y + 155))

    # High score
    best_text = font.render("HIGH SCORE: " + str(high_score), True, ACCENT_COLOR)
    screen.blit(best_text, (WIDTH // 2 - best_text.get_width() // 2, panel_y + 215))

    # New record message or original funny message
    if new_record:
        message = font.render("NEW HIGH SCORE! AMAZING!", True, SNAKE_COLOR)
    else:
        message = small_font.render("SAYANG GANAP NA MAMAW KA SANA", True, MUTED_COLOR)

    screen.blit(message, (WIDTH // 2 - message.get_width() // 2, panel_y + 260))

    # Instructions
    instructions = small_font.render("R = Ra Game Ulit      Q = Mahena Ayaw Agad", True, TEXT_COLOR)
    screen.blit(instructions, (WIDTH // 2 - instructions.get_width() // 2, panel_y + 310))


def draw_game(snake, food, score):
    """Draw the background, grid, food, snake and score."""
    screen.fill(BACKGROUND_COLOR)
    for x in range(0, WIDTH, CELL_SIZE):                 # grid lines
        pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, y), (WIDTH, y))
    draw_square(food, FOOD_COLOR)
    for part in snake[1:]:
        draw_square(part, SNAKE_COLOR)
    draw_square(snake[0], HEAD_COLOR)
    draw_text("Score: " + str(score) + "   |   Best: " + str(high_score), 10)


# ============================================================
#  PART 4: THE GAME LOOP  (events -> update -> draw)
# ============================================================
snake, direction, food, score, grow = new_game()
game_over = False
running = True

# NEW: Load high score when the game starts
high_score = load_high_score()
new_record = False

while running:
    # ---- 1. EVENTS: read the keyboard ----
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if game_over:
                if event.key == pygame.K_r:                  # R = play again
                    snake, direction, food, score, grow = new_game()
                    game_over = False
                    new_record = False
                    SPEED = 10
                elif event.key == pygame.K_q:                # Q = quit
                    running = False
            # The "!=" checks stop the snake from turning back into itself
            elif event.key == pygame.K_w and direction != (0, 1):
                direction = (0, -1)
            elif event.key == pygame.K_s and direction != (0, -1):
                direction = (0, 1)
            elif event.key == pygame.K_a and direction != (1, 0):
                direction = (-1, 0)
            elif event.key == pygame.K_d and direction != (-1, 0):
                direction = (1, 0)

    # ---- 2. UPDATE: move the snake and check what happened ----
    if not game_over:
        head_x, head_y = snake[0]
        new_head = (head_x + direction[0], head_y + direction[1])

        if WALLS_KILL:
            if new_head[0] < 0 or new_head[0] >= GRID_WIDTH or new_head[1] < 0 or new_head[1] >= GRID_HEIGHT:
                game_over = True
        else:                                                # wrap around
            new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)

        if new_head in snake:                                # hit itself
            game_over = True

        if not game_over:
            snake.insert(0, new_head)                        # add the new head
            if new_head == food:                             # ate the food
                score = score + POINTS_PER_FOOD
                SPEED = SPEED + 1
                grow = grow + GROW_PER_FOOD
                food = place_food(snake)
            if grow > 0:
                grow = grow - 1                              # keep the tail: snake grows
            else:
                snake.pop()                                  # remove the tail: same length

    # NEW: Check and save high score after game over
    if game_over and score > high_score:
        high_score = score
        save_high_score(high_score)
        new_record = True

    # ---- 3. DRAW: paint the new frame ----
    draw_game(snake, food, score)

    if game_over:
        draw_game_over(score, high_score, new_record)

    pygame.display.flip()
    clock.tick(SPEED)

pygame.quit()
