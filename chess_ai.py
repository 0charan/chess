import pygame
import chess
import sys
import os

pygame.init()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

WIDTH, HEIGHT = 480, 480
SQ = WIDTH // 8
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess AI")

WHITE_COLOR = (240, 217, 181)
BROWN_COLOR = (181, 136, 99)
board = chess.Board()

pieces = {}
piece_files = {
    'p': 'black-pawn.png', 'r': 'black-rook.png', 'n': 'black-knight.png',
    'b': 'black-bishop.png', 'q': 'black-queen.png', 'k': 'black-king.png',
    'P': 'white-pawn.png', 'R': 'white-rook.png', 'N': 'white-knight.png',
    'B': 'white-bishop.png', 'Q': 'white-queen.png', 'K': 'white-king.png'
}

for symbol, filename in piece_files.items():
    path = os.path.join(BASE_DIR, filename)
    try:
        img = pygame.image.load(path)
        pieces[symbol] = pygame.transform.scale(img, (SQ, SQ))
    except pygame.error:
        print(f"Error: Could not find {filename} at {path}")
        sys.exit()

def draw_gamestate():
    for r in range(8):
        for c in range(8):
            color = WHITE_COLOR if (r + c) % 2 == 0 else BROWN_COLOR
            pygame.draw.rect(screen, color, (c * SQ, r * SQ, SQ, SQ))
    if selected_square is not None:
        r = 7 - (selected_square // 8)
        c = selected_square % 8
        pygame.draw.rect(screen, (0, 255, 0), (c * SQ, r * SQ, SQ, SQ), 3)
        for move in board.legal_moves:
            if move.from_square == selected_square:
                rr = 7 - (move.to_square // 8)
                cc = move.to_square % 8
                pygame.draw.circle(screen, (0, 0, 255), (cc * SQ + SQ // 2, rr * SQ + SQ // 2), 8)
    for sq in chess.SQUARES:
        piece = board.piece_at(sq)
        if piece:
            r = 7 - (sq // 8)
            c = sq % 8
            screen.blit(pieces[piece.symbol()], (c * SQ, r * SQ))

def evaluate(b):
    values = {'p': 1, 'n': 3, 'b': 3, 'r': 5, 'q': 9, 'k': 0}
    score = 0
    for sq in chess.SQUARES:
        p = b.piece_at(sq)
        if p:
            val = values[p.symbol().lower()]
            score += val if p.color == chess.WHITE else -val
    return score

def minimax(b, depth, alpha, beta, is_max):
    if depth == 0 or b.is_game_over():
        return evaluate(b)
    if is_max:
        best = -9999
        for m in b.legal_moves:
            b.push(m)
            val = minimax(b, depth - 1, alpha, beta, False)
            b.pop()
            best = max(best, val)
            alpha = max(alpha, val)
            if beta <= alpha:
                break
        return best
    else:
        best = 9999
        for m in b.legal_moves:
            b.push(m)
            val = minimax(b, depth - 1, alpha, beta, True)
            b.pop()
            best = min(best, val)
            beta = min(beta, val)
            if beta <= alpha:
                break
        return best

def ai_move():
    best_move = None
    best_val = 9999
    for m in board.legal_moves:
        board.push(m)
        val = minimax(board, 2, -9999, 9999, True)
        board.pop()
        if val < best_val:
            best_val = val
            best_move = m
    if best_move:
        board.push(best_move)

selected_square = None
clock = pygame.time.Clock()

while True:
    draw_gamestate()
    pygame.display.flip()

    if board.is_game_over():
        print("Game Over:", board.result())
        pygame.time.wait(3000)
        break

    if board.turn == chess.BLACK:
        pygame.time.wait(500)
        ai_move()
        continue

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            col = x // SQ
            row = 7 - (y // SQ)
            sq = chess.square(col, row)

            if selected_square is None:
                piece = board.piece_at(sq)
                if piece and piece.color == chess.WHITE:
                    selected_square = sq
            else:
                move = None
                for legal_move in board.legal_moves:
                    if legal_move.from_square == selected_square and legal_move.to_square == sq:
                        move = legal_move
                        break
                if move:
                    board.push(move)
                selected_square = None

    clock.tick(60)