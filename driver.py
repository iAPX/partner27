import chess
import chess.polyglot
import os
import time

board: chess.Board = chess.Board()

noOption: [str] = ["uci", "isready"]

VERSION = "0.0.2"

# Using Fischer's suggested values
PIECE_VALUES: dict = {
    chess.PAWN: 100,
    chess.KNIGHT: 300,
    chess.BISHOP: 325,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0
}

# Piece-square tables
PAWN_SQUARE_EVAL = [
0,0,0,0,0,0,0,0,
50,50,50,50,50,50,50,50,
10,10,20,30,30,20,10,10,
5,5,10,25,25,10,5,5,
0,0,0,20,20,0,0,0,
5,-5,-10,0,0,-10,-5,5,
5,10,10,-20,-20,10,10,5,
0,0,0,0,0,0,0,0
]

KNIGHT_SQUARE_EVAL = [
-50,-40,-30,-30,-30,-30,-40,-50,
-40,-20,0,0,0,0,-20,-40,
-30,0,10,15,15,10,0,-30,
-30,5,15,20,20,15,5,-30,
-30,5,15,20,20,15,5,-30,
-30,0,10,15,15,10,0,-30,
-40,-20,0,0,0,0,-20,-40,
-50,-40,-30,-30,-30,-30,-40,-50,
]

BISHOP_SQUARE_EVAL = [
-20,-10,-10,-10,-10,-10,-10,-20,
-10,0,0,0,0,0,0,-10,
-10,0,5,10,10,5,0,-10,
-10,5,5,10,10,5,5,-10,
-10,0,10,10,10,10,0,-10,
-10,10,10,10,10,10,10,-10,
-10,5,0,0,0,0,5,-10,
-20,-10,-10,-10,-10,-10,-10,-20
]

ROOK_SQUARE_EVAL = [
0,0,0,0,0,0,0,0,
5,10,10,10,10,10,10,5,
-5,0,0,0,0,0,0,-5,
-5,0,0,0,0,0,0,-5,
-5,0,0,0,0,0,0,-5,
-5,0,0,0,0,0,0,-5,
-5,0,0,0,0,0,0,-5,
0,0,0,5,5,0,0,0,
]

QUEEN_SQUARE_EVAL = [
-20,-10,-10,-5,-5,-10,-10,-20,
-10,0,0,0,0,0,0,-10,
-10,0,5,5,5,5,0,-10,
-5,0,5,5,5,5,0,-5,
0,0,5,5,5,5,0,-5,
-10,5,5,5,5,5,0,-10,
-10,0,5,0,0,0,0,-10,
-20,-10,-10,-5,-5,-10,-10,-20
]

KING_SQUARE_EVAL = [
-30,-40,-40,-50,-50,-40,-40,-30,
-30,-40,-40,-50,-50,-40,-40,-30,
-30,-40,-40,-50,-50,-40,-40,-30,
-30,-40,-40,-50,-50,-40,-40,-30,
-20,-30,-30,-40,-40,-30,-30,-20,
-10,-20,-20,-20,-20,-20,-20,-10,
20,20,0,0,0,0,20,20,
20,30,10,0,0,10,30,20
]

PIECE_SQUARE_TABLES: dict = {
    chess.PAWN: PAWN_SQUARE_EVAL,
    chess.KNIGHT: KNIGHT_SQUARE_EVAL,
    chess.BISHOP: BISHOP_SQUARE_EVAL,
    chess.ROOK: ROOK_SQUARE_EVAL,
    chess.QUEEN: QUEEN_SQUARE_EVAL,
    chess.KING: KING_SQUARE_EVAL,
}

# MVV-LVA move ordering score: higher = more likely to be good
PIECE_VALUES_ORDER: dict = {
    chess.PAWN: 1,
    chess.KNIGHT: 2,
    chess.BISHOP: 3,
    chess.ROOK: 4,
    chess.QUEEN: 5,
}

def move_score(board: chess.Board, move: chess.Move) -> int:
    """Score a move for ordering (MVV-LVA + pst delta for quiet moves)."""
    score = 0
    victim = board.piece_at(move.to_square)
    if victim:
        score = 10000 * PIECE_VALUES_ORDER.get(victim.piece_type, 0) - PIECE_VALUES_ORDER.get(board.piece_at(move.from_square).piece_type, 0)
    if move.promotion:
        score += 10000 + PIECE_VALUES_ORDER.get(move.promotion, 0)
    else:
        # Quiet move: score by piece-square table delta (improvement)
        mover = board.piece_at(move.from_square)
        pst = PIECE_SQUARE_TABLES[mover.piece_type]
        old_idx = chess.square_mirror(move.from_square) if mover.color == chess.WHITE else move.from_square
        new_idx = chess.square_mirror(move.to_square) if mover.color == chess.WHITE else move.to_square
        score = pst[new_idx] - pst[old_idx]
    return score

# Evaluates a board based on total centipawn value of white pieces - total centipawn value of black pieces
def evaluation(board: chess.Board) -> int:
    value = 0

    for square, piece in board.piece_map().items():
        index = chess.square_mirror(square) if piece.color == chess.WHITE else square
        material = PIECE_VALUES[piece.piece_type]
        positional = PIECE_SQUARE_TABLES[piece.piece_type][index]

        score = material + positional

        value += score if piece.color == chess.WHITE else -score

    return value

def findMove(
    board: chess.Board,
    depth: int
) -> tuple[chess.Move | None, int]:

    bestEval = -INFINITY
    bestMove = None
    totalNodes = 0

    alpha = -INFINITY
    beta = INFINITY

    bestPV = []
    moves = sorted(board.legal_moves, key=lambda m: move_score(board, m), reverse=True)
    for move in moves:
        board.push(move)
        score, pv, nodes = negamax(board, depth - 1, -beta, -alpha)
        score = -score
        totalNodes += nodes
        board.pop()

        if score > bestEval:
            bestEval = score
            bestMove = move
            bestPV = [move] + pv

        alpha = max(alpha, score)

    return bestMove, bestEval, totalNodes, bestPV

# find the value of a position through negamax search at a given depth
MATE_SCORE = 100_000
INFINITY = 1_000_000

def negamax(
    board: chess.Board,
    depth: int,
    alpha: int,
    beta: int
) -> tuple[int, list[chess.Move], int]:

    if board.is_checkmate():
        return -MATE_SCORE - depth, [], 1

    if board.is_game_over():
        return 0, [], 1

    if depth <= 0:
        return evaluation(board) if board.turn else -evaluation(board), [], 1

    bestEval = -INFINITY
    bestPV = []
    totalNodes = 1

    moves = sorted(board.legal_moves, key=lambda m: move_score(board, m), reverse=True)
    for move in moves:
        board.push(move)
        score, pv, nodes = negamax(board, depth - 1, -beta, -alpha)
        score = -score
        totalNodes += nodes
        board.pop()

        if score > bestEval:
            bestEval = score
            bestPV = [move] + pv

        alpha = max(alpha, score)
        if alpha >= beta:
            break

    return bestEval, bestPV, totalNodes

def simpleCommand(operation: str):
    if operation == "uci":
        print(f"id name Partner'27 aka ChessEngine, version {VERSION}")
        print("id author Alain Lou and Philippe 'iAPX' Vigier (https://github.com/iAPX/partner27)")
        print("uciok")
    elif operation == "isready":
        print("readyok")
    elif operation == "ucinewgame":
        board.reset()

def handleCommand(operation: str, parameters: [str]):
    global board

    if operation == "position":
        parts = parameters.split()
        if "startpos" in parts:
            board.reset()
            idx = parts.index("startpos")
            moves = parts[idx + 1:]
        elif "fen" in parts:
            idx = parts.index("fen")
            fen_parts = parts[idx + 1:idx + 7]
            fen = " ".join(fen_parts)
            moves = parts[idx + 7:]
            board = chess.Board(fen)
        else:
            moves = parts

        # Now handles the optional moves
        for moveStr in moves:
            if moveStr == "moves":
                continue
            board.push_uci(moveStr)

    elif operation == "go":
        # Check Polyglot opening book (short-circuit)
        book_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "private", "openings.bin")
        if os.path.exists(book_path):
            book = chess.polyglot.MemoryMappedReader(book_path)
            entries = list(book.find_all(board))
            if entries:
                move = book.find(board).move
                board.push(move)
                print("info nodes 0")
                print(f"bestmove {move.uci()}")
                book.close()
                return

        startTime = time.perf_counter()

        # Fixed Depth 4
        depth = 4
        print(f"info depth {depth}")
        toMove, evaluation, totalNodes, pv = findMove(board, depth+1)
        elapsedTime = int((time.perf_counter() - startTime) * 1000) + 1
        pvString = " ".join(move.uci() for move in pv)
        nps = int(totalNodes * 1000 / elapsedTime)
        print(f"info depth {depth} score cp {evaluation} nodes {totalNodes} nps {nps} time {elapsedTime} pv {pvString}")

        board.push(toMove)
        print("bestmove", toMove)
        # Exit if game is over (lichess-bot doesn't send quit)
        if board.is_game_over():
            break

# We can make this I/O loop async eventually
while True:
    line = input().strip()

    if not line:
        continue

    operation, _, parameters = line.partition(" ")

    if operation == "quit":
        break
    elif operation in ("uci", "isready"):
        simpleCommand(operation)
    else:
        handleCommand(operation, parameters)
