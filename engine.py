# positive = good square, negative = bad square
# white's perspective (black just gets it flipped)

PAWN_TABLE = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5, 5, 10, 25, 25, 10, 5, 5],
    [0, 0, 0, 20, 20, 0, 0, 0],
    [5, -5, -10, 0, 0, -10, -5, 5],
    [5, 10, 10, -20, -20, 10, 10, 5],
    [0, 0, 0, 0, 0, 0, 0, 0],
]

KNIGHT_TABLE = [
    [-50, -10, -30, -30, -30, -30, -10, -50],
    [-40, -20, 0, 0, 0, 0, -20, -40],
    [-30, 0, 10, 15, 15, 10, 0, -30],
    [-30, 5, 15, 20, 20, 15, 5, -30],
    [-30, 0, 15, 20, 20, 15, 0, -30],
    [-30, 5, 10, 15, 15, 10, 5, -30],
    [-40, -20, 0, 5, 5, 0, -20, -40],
    [-50, -10, -30, -30, -30, -30, -10, -50],
]

BISHOP_TABLE = [
    [-20, -10, -10, -10, -10, -10, -10, -20],
    [-10, 0, 0, 0, 0, 0, 0, -10],
    [-10, 0, 5, 10, 10, 5, 0, -10],
    [-10, 5, 5, 10, 10, 5, 5, -10],
    [-10, 0, 10, 10, 10, 10, 0, -10],
    [-10, 10, 10, 10, 10, 10, 10, -10],
    [-10, 5, 0, 0, 0, 0, 5, -10],
    [-20, -10, -10, -10, -10, -10, -10, -20],
]

ROOK_TABLE = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [5, 10, 10, 10, 10, 10, 10, 5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [0, 0, 0, 5, 5, 0, 0, 0],
]

QUEEN_TABLE = [
    [-20, -10, -10, -5, -5, -10, -10, -20],
    [-10, 0, 0, 0, 0, 0, 0, -10],
    [-10, 0, 5, 5, 5, 5, 0, -10],
    [-5, 0, 5, 5, 5, 5, 0, -5],
    [0, 0, 5, 5, 5, 5, 0, -5],
    [-10, 5, 5, 5, 5, 5, 0, -10],
    [-10, 0, 5, 0, 0, 0, 0, -10],
    [-20, -10, -10, -5, -5, -10, -10, -20],
]

KING_TABLE = [
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-20, -30, -30, -40, -40, -30, -30, -20],
    [-10, -20, -20, -20, -20, -20, -20, -10],
    [20, 20, 0, 0, 0, 0, 20, 20],
    [20, 30, 10, 0, 0, 10, 30, 20],
]

PIECE_TABLES = {
    "P": PAWN_TABLE,
    "N": KNIGHT_TABLE,
    "B": BISHOP_TABLE,
    "R": ROOK_TABLE,
    "Q": QUEEN_TABLE,
    "K": KING_TABLE,
}


class GameState:
    def __init__(self):
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP"] * 8,
            ["--"] * 8,
            ["--"] * 8,
            ["--"] * 8,
            ["--"] * 8,
            ["wP"] * 8,
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],
        ]
        self.move_log = []
        self.whiteToMove = True
        self.enpassant_target = None
        # castling rights: wK/wQ = white kingside/queenside, bK/bQ = black
        self.castling_rights = {"wK": True, "wQ": True, "bK": True, "bQ": True}

    # ─────────────────────────────────────────────────────────────────────────

    # function for three fold repetition

    def get_board_key(self):
        return (
            tuple(tuple(row) for row in self.board),
            self.whiteToMove,
            tuple(self.castling_rights.values()),
        )

    def is_threefold_repitition(self):
        if len(self.move_log) < 8:
            return False
        current = self.get_board_key()
        count = sum(1 for log in self.move_log if log.get("board_key") == current)
        return count >= 2

    # _________________________________________________________________

    def make_move(self, start, end, promotion_choice="Q"):
        startRow, startCol = start
        endRow, endCol = end
        piece = self.board[startRow][startCol]

        self.move_log.append(
            {
                "board_key": self.get_board_key(),
                "start": start,
                "end": end,
                "piece": piece,
                "captured": self.board[endRow][endCol],
                "ep": self.enpassant_target,
                "castling": dict(self.castling_rights),
            }
        )

        prev_ep = self.enpassant_target
        self.enpassant_target = None

        # En passant capture
        if piece[1] == "P" and (endRow, endCol) == prev_ep:
            self.board[startRow][endCol] = "--"

        # New en passant target
        if piece[1] == "P" and abs(endRow - startRow) == 2:
            self.enpassant_target = ((startRow + endRow) // 2, endCol)

        # Castling: also move the rook
        if piece[1] == "K" and abs(endCol - startCol) == 2:
            rook_col, rook_dst = (7, 5) if endCol == 6 else (0, 3)
            self.board[startRow][rook_dst] = self.board[startRow][rook_col]
            self.board[startRow][rook_col] = "--"

        # Move piece
        self.board[endRow][endCol] = piece
        self.board[startRow][startCol] = "--"

        # Promotion
        if piece == "wP" and endRow == 0:
            self.board[endRow][endCol] = "w" + promotion_choice
        elif piece == "bP" and endRow == 7:
            self.board[endRow][endCol] = "b" + promotion_choice

        # Update castling rights
        if piece == "wK":
            self.castling_rights["wK"] = False
            self.castling_rights["wQ"] = False
        elif piece == "bK":
            self.castling_rights["bK"] = False
            self.castling_rights["bQ"] = False
        if start == (7, 7):
            self.castling_rights["wK"] = False
        if start == (7, 0):
            self.castling_rights["wQ"] = False
        if start == (0, 7):
            self.castling_rights["bK"] = False
        if start == (0, 0):
            self.castling_rights["bQ"] = False
        # Rook captured on its home square loses that right too
        if end == (7, 7):
            self.castling_rights["wK"] = False
        if end == (7, 0):
            self.castling_rights["wQ"] = False
        if end == (0, 7):
            self.castling_rights["bK"] = False
        if end == (0, 0):
            self.castling_rights["bQ"] = False

        self.whiteToMove = not self.whiteToMove

    # ─────────────────────────────────────────────────────────────────────────
    def undo_move(self):
        if not self.move_log:
            return
        log = self.move_log.pop()
        start, end = log["start"], log["end"]
        moved_piece, captured_piece = log["piece"], log["captured"]
        startRow, startCol = start
        endRow, endCol = end

        self.board[startRow][startCol] = moved_piece
        self.board[endRow][endCol] = captured_piece
        self.enpassant_target = log["ep"]
        self.castling_rights = log["castling"]

        # Restore en passant captured pawn
        if moved_piece[1] == "P" and (endRow, endCol) == log["ep"]:
            enemy = "b" if moved_piece[0] == "w" else "w"
            self.board[startRow][endCol] = enemy + "P"

        # Restore rook when undoing castling
        if moved_piece[1] == "K" and abs(endCol - startCol) == 2:
            rook_col, rook_dst = (7, 5) if endCol == 6 else (0, 3)
            self.board[startRow][rook_col] = self.board[startRow][rook_dst]
            self.board[startRow][rook_dst] = "--"

        self.whiteToMove = not self.whiteToMove

    # ─────────────────────────────────────────────────────────────────────────
    def get_valid_moves(self):
        current_color = "w" if self.whiteToMove else "b"
        moves = []
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p != "--" and p.startswith(current_color):
                    moves.extend(self.get_piece_moves((r, c)))
        valid = []
        for move in moves:
            self.make_move(move[0], move[1])
            if not self.in_check(current_color):
                valid.append(move)
            self.undo_move()
        return valid

    def is_checkmate(self):
        color = "w" if self.whiteToMove else "b"
        return len(self.get_valid_moves()) == 0 and self.in_check(color)

    def is_stalemate(self):
        color = "w" if self.whiteToMove else "b"
        return len(self.get_valid_moves()) == 0 and not self.in_check(color)

    def in_check(self, color):
        king_pos = None
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == color + "K":
                    king_pos = (r, c)
                    break
            if king_pos:
                break
        if king_pos is None:
            return False
        return self.is_square_attacked(king_pos[0], king_pos[1], color)

    def is_square_attacked(self, row, col, defending_color):
        """True if (row, col) is attacked by any enemy piece.
        Uses skip_castling=True to prevent infinite recursion."""
        enemy = "b" if defending_color == "w" else "w"
        for r in range(8):
            for c in range(8):
                if self.board[r][c].startswith(enemy):
                    for move in self.get_piece_moves((r, c), skip_castling=True):
                        if move[1] == (row, col):
                            return True
        return False

    # ─────────────────────────────────────────────────────────────────────────
    def get_piece_moves(self, pos, skip_castling=False):
        moves = []
        row, col = pos
        piece = self.board[row][col]

        directions = {
            "wR": [(-1, 0), (1, 0), (0, -1), (0, 1)],
            "bR": [(-1, 0), (1, 0), (0, -1), (0, 1)],
            "wB": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
            "bB": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
            "wQ": [
                (-1, 0),
                (1, 0),
                (0, -1),
                (0, 1),
                (-1, -1),
                (-1, 1),
                (1, -1),
                (1, 1),
            ],
            "bQ": [
                (-1, 0),
                (1, 0),
                (0, -1),
                (0, 1),
                (-1, -1),
                (-1, 1),
                (1, -1),
                (1, 1),
            ],
            "wK": [
                (-1, 0),
                (1, 0),
                (0, -1),
                (0, 1),
                (-1, -1),
                (-1, 1),
                (1, -1),
                (1, 1),
            ],
            "bK": [
                (-1, 0),
                (1, 0),
                (0, -1),
                (0, 1),
                (-1, -1),
                (-1, 1),
                (1, -1),
                (1, 1),
            ],
            "wN": [
                (-2, -1),
                (-2, 1),
                (-1, -2),
                (-1, 2),
                (1, -2),
                (1, 2),
                (2, -1),
                (2, 1),
            ],
            "bN": [
                (-2, -1),
                (-2, 1),
                (-1, -2),
                (-1, 2),
                (1, -2),
                (1, 2),
                (2, -1),
                (2, 1),
            ],
        }

        # ── Pawn ─────────────────────────────────────────────────────────────
        if piece[1] == "P":
            move_dir = -1 if piece[0] == "w" else 1
            start_row = 6 if piece[0] == "w" else 1
            enemy = "b" if piece[0] == "w" else "w"
            nr = row + move_dir
            if 0 <= nr < 8 and self.board[nr][col] == "--":
                moves.append(((row, col), (nr, col)))
                nr2 = row + 2 * move_dir
                if row == start_row and self.board[nr2][col] == "--":
                    moves.append(((row, col), (nr2, col)))
            for dc in [-1, 1]:
                nc = col + dc
                if 0 <= nc < 8 and 0 <= nr < 8:
                    target = self.board[nr][nc]
                    if target.startswith(enemy):
                        moves.append(((row, col), (nr, nc)))
                    elif self.enpassant_target == (nr, nc):
                        moves.append(((row, col), (nr, nc)))

        # ── Knight / King ─────────────────────────────────────────────────────
        elif piece[1] in "NK":
            for dr, dc in directions[piece]:
                er, ec = row + dr, col + dc
                if 0 <= er < 8 and 0 <= ec < 8:
                    if self.board[er][ec] == "--" or self.board[er][ec][0] != piece[0]:
                        moves.append(((row, col), (er, ec)))

            # ── Castling ─────────────────────────────────────────────────────
            if piece[1] == "K" and not skip_castling:
                color = piece[0]
                back = 7 if color == "w" else 0

                if (row, col) == (back, 4) and not self.in_check(color):
                    # Kingside: f & g empty and safe
                    if self.castling_rights[color + "K"]:
                        if (
                            self.board[back][5] == "--"
                            and self.board[back][6] == "--"
                            and not self.is_square_attacked(back, 5, color)
                            and not self.is_square_attacked(back, 6, color)
                        ):
                            moves.append(((row, col), (back, 6)))

                    # Queenside: b, c, d empty; c & d safe (king passes d then c)
                    if self.castling_rights[color + "Q"]:
                        if (
                            self.board[back][3] == "--"
                            and self.board[back][2] == "--"
                            and self.board[back][1] == "--"
                            and not self.is_square_attacked(back, 3, color)
                            and not self.is_square_attacked(back, 2, color)
                        ):
                            moves.append(((row, col), (back, 2)))

        # ── Sliding pieces ────────────────────────────────────────────────────
        elif piece[1] in "RBQ":
            for dr, dc in directions[piece]:
                for i in range(1, 8):
                    er, ec = row + dr * i, col + dc * i
                    if not (0 <= er < 8 and 0 <= ec < 8):
                        break
                    target = self.board[er][ec]
                    if target == "--":
                        moves.append(((row, col), (er, ec)))
                    elif target[0] != piece[0]:
                        moves.append(((row, col), (er, ec)))
                        break
                    else:
                        break

        return moves

    # _________________________________________________________________

    # ─────────────────────────────────────────────────────────────────────────
    def evaluateBoard(self):
        piece_values = {"K": 1000, "Q": 9, "R": 5, "B": 3, "N": 3, "P": 1}
        score = 0

        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece != "--":
                    v = piece_values[piece[1]]
                    table = PIECE_TABLES[piece[1]]
                    if piece[0] == "w":
                        score += v + table[r][c] / 100
                    else:
                        score -= v + table[7 - r][c] / 100

        return score


# ─────────────────────────────────────────────────────────────────────────────

transpose_table = {}


def minimax(gs, depth, alpha, beta, maximizing):
    key = gs.get_board_key()

    if key in transpose_table and transpose_table[key]["depth"] >= depth:
        return transpose_table[key]["score"], transpose_table[key]["move"]

    if depth == 0:
        return gs.evaluateBoard(), None

    moves = gs.get_valid_moves()
    if not moves:
        color = "w" if gs.whiteToMove else "b"
        if gs.in_check(color):
            return (-float("inf") if maximizing else float("inf")), None
        return 0, None

    # Prefer captures and castling early
    moves.sort(
        key=lambda m: (gs.board[m[1][0]][m[1][1]] != "--", abs(m[1][1] - m[0][1]) == 2),
        reverse=True,
    )

    best_move = None
    if maximizing:
        best_eval = -float("inf")
        for move in moves:
            gs.make_move(move[0], move[1])
            score, _ = minimax(gs, depth - 1, alpha, beta, False)
            gs.undo_move()
            if score > best_eval:
                best_eval, best_move = score, move
            alpha = max(alpha, score)
            if beta <= alpha:
                break
    else:
        best_eval = float("inf")
        for move in moves:
            gs.make_move(move[0], move[1])
            score, _ = minimax(gs, depth - 1, alpha, beta, True)
            gs.undo_move()
            if score < best_eval:
                best_eval, best_move = score, move
            beta = min(beta, score)
            if beta <= alpha:
                break

    # ← OUTSIDE both loops, saves for BOTH branches
    transpose_table[key] = {"score": best_eval, "move": best_move, "depth": depth}
    return best_eval, best_move
