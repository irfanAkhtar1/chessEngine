import pygame
from engine import GameState, minimax

# ─────────────────────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────────────────────
TILE = 75
WIDTH = HEIGHT = TILE * 8  # 600 × 600
LIGHT = (240, 217, 181)
DARK = (181, 136, 99)

STATE_COLOR_CHOICE = "color_choice"
STATE_PLAYING = "playing"
STATE_PROMOTION = "promotion"
STATE_GAME_OVER = "game_over"

AI_DEPTH = 3  # increase for stronger AI (slower), decrease for faster
PROMO_PIECES = ["Q", "R", "B", "N"]

# ─────────────────────────────────────────────────────────────────────────────
# Init
# ─────────────────────────────────────────────────────────────────────────────
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess Engine")
clock = pygame.time.Clock()

font_xl = pygame.font.SysFont("Arial", 52, bold=True)
font_lg = pygame.font.SysFont("Arial", 36, bold=True)
font_md = pygame.font.SysFont("Arial", 28)
font_sm = pygame.font.SysFont("Arial", 20)

# Load + scale piece images
PIECE_NAMES = ["bK", "bQ", "bR", "bB", "bN", "bP", "wK", "wQ", "wR", "wB", "wN", "wP"]
piece_images = {}
for _name in PIECE_NAMES:
    _img = pygame.image.load(f"assets/pieces/{_name}.png")
    piece_images[_name] = pygame.transform.scale(_img, (TILE, TILE))

# ─────────────────────────────────────────────────────────────────────────────
# Game state variables
# ─────────────────────────────────────────────────────────────────────────────
gs = GameState()
state = STATE_COLOR_CHOICE
player_color = "w"
ai_color = "b"
selected_piece = None
valid_moves = []
pending_promo = None  # (start, end) waiting for promotion choice
game_over_msg = ""
is_in_check = False
promo_rects = []  # populated by draw_promotion_menu()


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────
def reset():
    global gs, state, player_color, ai_color
    global selected_piece, valid_moves, pending_promo, game_over_msg, is_in_check
    gs = GameState()
    state = STATE_COLOR_CHOICE
    player_color = "w"
    ai_color = "b"
    selected_piece = None
    valid_moves = []
    pending_promo = None
    game_over_msg = ""
    is_in_check = False


def board_to_screen(row, col):
    """Board (row, col) → top-left screen pixel. Board flips when playing as black."""
    if player_color == "b":
        return (7 - col) * TILE, (7 - row) * TILE
    return col * TILE, row * TILE


def screen_to_board(sx, sy):
    """Screen pixel → board (row, col)."""
    sc, sr = sx // TILE, sy // TILE
    if player_color == "b":
        return 7 - sr, 7 - sc
    return sr, sc


def after_move():
    """Run checks after any move is committed."""
    global state, game_over_msg, is_in_check
    if gs.is_checkmate():
        winner = "Black" if gs.whiteToMove else "White"
        game_over_msg = f"Checkmate!  {winner} wins"
        state = STATE_GAME_OVER
        is_in_check = False
    elif gs.is_stalemate():
        game_over_msg = "Stalemate — it's a draw!"
        state = STATE_GAME_OVER
        is_in_check = False
    if gs.is_threefold_repitition():
        state = STATE_GAME_OVER
        game_over_msg = "Draw by threefold repetition!"
    else:
        current = "w" if gs.whiteToMove else "b"
        is_in_check = gs.in_check(current)


# ─────────────────────────────────────────────────────────────────────────────
# Draw functions
# ─────────────────────────────────────────────────────────────────────────────
def draw_board():
    for r in range(8):
        for c in range(8):
            color = LIGHT if (r + c) % 2 == 0 else DARK
            sx, sy = board_to_screen(r, c)
            pygame.draw.rect(screen, color, (sx, sy, TILE, TILE))

    # ── Coordinates ─────────────────────
    numbers = ["8", "7", "6", "5", "4", "3", "2", "1"]
    alphabets = ["a", "b", "c", "d", "e", "f", "g", "h"]

    if player_color == "b":
        numbers = numbers[::-1]
        alphabets = alphabets[::-1]

    # LEFT SIDE (fixed position)
    for i in range(8):
        y = i * TILE
        txt = font_sm.render(numbers[i], True, (0, 0, 0))
        screen.blit(txt, (4, y + 4))

    # BOTTOM SIDE (fixed position)
    for i in range(8):
        x = i * TILE
        txt = font_sm.render(alphabets[i], True, (0, 0, 0))
        screen.blit(txt, (x + TILE - 16, HEIGHT - 18))


def draw_pieces():
    for r in range(8):
        for c in range(8):
            piece = gs.board[r][c]
            if piece != "--":
                sx, sy = board_to_screen(r, c)
                # Tint king red when in check
                if is_in_check and piece == (("w" if gs.whiteToMove else "b") + "K"):
                    tint = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
                    tint.fill((220, 50, 50, 130))
                    screen.blit(piece_images[piece], (sx, sy))
                    screen.blit(tint, (sx, sy))
                else:
                    screen.blit(piece_images[piece], (sx, sy))


def draw_highlights():
    if selected_piece is None:
        return
    sr, sc = selected_piece
    sx, sy = board_to_screen(sr, sc)

    # Selected square glow
    hl = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    hl.fill((247, 247, 70, 180))
    screen.blit(hl, (sx, sy))

    # Valid move indicators
    for move in valid_moves:
        er, ec = move[1]
        mx, my = board_to_screen(er, ec)
        dot = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        if gs.board[er][ec] != "--":
            # Capture target: red ring
            pygame.draw.rect(dot, (200, 60, 60, 140), (0, 0, TILE, TILE))
            pygame.draw.rect(dot, (0, 0, 0, 0), (6, 6, TILE - 12, TILE - 12))
        else:
            # Empty square: dark dot
            pygame.draw.circle(
                dot, (30, 30, 30, 100), (TILE // 2, TILE // 2), TILE // 6
            )
        screen.blit(dot, (mx, my))


def draw_status_bar():
    """Tiny status text rendered over the board (top strip)."""
    if is_in_check:
        txt = font_md.render("⚠  Check!", True, (230, 60, 60))
        # Shadow
        shadow = font_md.render("⚠  Check!", True, (0, 0, 0))
        screen.blit(shadow, (WIDTH // 2 - txt.get_width() // 2 + 1, 5))
        screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 4))


def draw_color_choice():
    """Color-selection splash screen. Returns (white_btn_rect, black_btn_rect)."""
    screen.fill((28, 28, 45))

    title = font_xl.render("♟  Chess Engine", True, (255, 255, 255))
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 70))

    sub = font_md.render("Choose your side:", True, (170, 170, 200))
    screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 160))

    mx, my = pygame.mouse.get_pos()

    wb = pygame.Rect(75, 240, 190, 85)
    bb = pygame.Rect(335, 240, 190, 85)

    # White button
    wc = (245, 245, 245) if wb.collidepoint(mx, my) else (210, 210, 210)
    pygame.draw.rect(screen, wc, wb, border_radius=14)
    wlbl = font_lg.render("White", True, (30, 30, 30))
    screen.blit(
        wlbl, (wb.centerx - wlbl.get_width() // 2, wb.centery - wlbl.get_height() // 2)
    )

    # Black button
    bc = (70, 70, 70) if bb.collidepoint(mx, my) else (40, 40, 40)
    pygame.draw.rect(screen, bc, bb, border_radius=14)
    pygame.draw.rect(screen, (130, 130, 130), bb, 2, border_radius=14)
    blbl = font_lg.render("Black", True, (220, 220, 220))
    screen.blit(
        blbl, (bb.centerx - blbl.get_width() // 2, bb.centery - blbl.get_height() // 2)
    )

    hint = font_sm.render("Press  R  anytime to restart", True, (90, 90, 110))
    screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 380))

    return wb, bb


def draw_promotion_menu():
    """Promotion overlay. Populates global promo_rects. Returns list of rects."""
    global promo_rects

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    screen.blit(overlay, (0, 0))

    pw, ph = 390, 140
    px = WIDTH // 2 - pw // 2
    py = HEIGHT // 2 - ph // 2

    pygame.draw.rect(screen, (40, 40, 60), (px, py, pw, ph), border_radius=16)
    pygame.draw.rect(screen, (140, 140, 200), (px, py, pw, ph), 2, border_radius=16)

    lbl = font_md.render("Promote pawn:", True, (210, 210, 255))
    screen.blit(lbl, (WIDTH // 2 - lbl.get_width() // 2, py + 8))

    box = 72
    gap = 8
    total = len(PROMO_PIECES) * box + (len(PROMO_PIECES) - 1) * gap
    bx0 = WIDTH // 2 - total // 2
    by = py + 48
    mx, my = pygame.mouse.get_pos()

    promo_rects = []
    for i, p in enumerate(PROMO_PIECES):
        bx = bx0 + i * (box + gap)
        rect = pygame.Rect(bx, by, box, box)
        promo_rects.append(rect)

        bg = (210, 210, 230) if rect.collidepoint(mx, my) else (165, 165, 185)
        pygame.draw.rect(screen, bg, rect, border_radius=10)

        img = pygame.transform.scale(piece_images[player_color + p], (60, 60))
        screen.blit(img, (bx + 6, by + 6))

    return promo_rects


def draw_game_over():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(WIDTH // 2 - 240, HEIGHT // 2 - 90, 480, 180)
    pygame.draw.rect(screen, (28, 28, 48), panel, border_radius=18)
    pygame.draw.rect(screen, (200, 175, 80), panel, 2, border_radius=18)

    msg = font_lg.render(game_over_msg, True, (255, 220, 70))
    hint = font_md.render("Press  R  to play again", True, (170, 170, 200))
    screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 44))
    screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT // 2 + 12))


# ─────────────────────────────────────────────────────────────────────────────
# Main loop
# ─────────────────────────────────────────────────────────────────────────────
running = True
wb_rect = bb_rect = None  # color-choice buttons (set each frame)

while running:
    clock.tick(60)

    # ── Events ───────────────────────────────────────────────────────────────
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Global restart key
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            reset()
            continue

        # ── Color choice ─────────────────────────────────────────────────────
        if state == STATE_COLOR_CHOICE:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if wb_rect and wb_rect.collidepoint(event.pos):
                    player_color = "w"
                    ai_color = "b"
                    state = STATE_PLAYING
                    after_move()  # update check flag for starting position (none)
                elif bb_rect and bb_rect.collidepoint(event.pos):
                    player_color = "b"
                    ai_color = "w"
                    state = STATE_PLAYING
                    after_move()

        # ── Playing ──────────────────────────────────────────────────────────
        elif state == STATE_PLAYING:
            is_player_turn = gs.whiteToMove == (player_color == "w")
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and is_player_turn
            ):
                row, col = screen_to_board(*event.pos)
                if not (0 <= row < 8 and 0 <= col < 8):
                    continue

                if selected_piece is None:
                    piece = gs.board[row][col]
                    if piece != "--" and piece.startswith(player_color):
                        selected_piece = (row, col)
                        valid_moves = [
                            m for m in gs.get_valid_moves() if m[0] == selected_piece
                        ]
                else:
                    move = (selected_piece, (row, col))
                    if move in valid_moves:
                        piece = gs.board[selected_piece[0]][selected_piece[1]]
                        # Check if this move is a promotion
                        if piece[1] == "P" and (row == 0 or row == 7):
                            pending_promo = move
                            selected_piece = None
                            valid_moves = []
                            state = STATE_PROMOTION
                        else:
                            gs.make_move(selected_piece, (row, col))
                            selected_piece = None
                            valid_moves = []
                            after_move()
                    else:
                        # Try to re-select another friendly piece
                        piece = gs.board[row][col]
                        if piece != "--" and piece.startswith(player_color):
                            selected_piece = (row, col)
                            valid_moves = [
                                m
                                for m in gs.get_valid_moves()
                                if m[0] == selected_piece
                            ]
                        else:
                            selected_piece = None
                            valid_moves = []

        # ── Promotion choice ─────────────────────────────────────────────────
        elif state == STATE_PROMOTION:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(promo_rects):
                    if rect.collidepoint(event.pos):
                        choice = PROMO_PIECES[i]
                        gs.make_move(pending_promo[0], pending_promo[1], choice)
                        pending_promo = None
                        state = STATE_PLAYING
                        after_move()
                        break

    # ── AI move ──────────────────────────────────────────────────────────────
    if state == STATE_PLAYING:
        is_ai_turn = gs.whiteToMove == (ai_color == "w")
        if is_ai_turn:
            maximizing = ai_color == "w"
            _, best_move = minimax(
                gs, AI_DEPTH, -float("inf"), float("inf"), maximizing
            )

            if best_move is None:
                fallback = gs.get_valid_moves()
                if fallback:
                    best_move = fallback[0]
            if best_move:
                gs.make_move(best_move[0], best_move[1], "Q")  # AI always picks queen
            after_move()

    # ── Render ───────────────────────────────────────────────────────────────
    if state == STATE_COLOR_CHOICE:
        wb_rect, bb_rect = draw_color_choice()
    else:
        pygame.display.set_caption(
            f"Chess Engine  |  {'White' if gs.whiteToMove else 'Black'} to move  |  Score: {gs.evaluateBoard()}"
        )
        draw_board()
        draw_highlights()
        draw_pieces()
        draw_status_bar()

        if state == STATE_PROMOTION:
            draw_promotion_menu()
        elif state == STATE_GAME_OVER:
            draw_game_over()

    pygame.display.flip()

pygame.quit()
