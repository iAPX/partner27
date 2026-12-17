import chess
import chess.polyglot
import os
import time

board: chess.Board = chess.Board()

noOption: [str] = ["uci", "isready"]

VERSION = "0.0.1"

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

def evaluation(board: chess.Board) -> int:
    value = 0

    for square, piece in board.piece_map().items():
        index = chess.square_mirror(square) if piece.color == chess.WHITE else square
        material = PIECE_VALUES[piece.piece_type]
        positional = PIECE_SQUARE_TABLES[piece.piece_type][index]

        score = material + positional

        value += score if piece.color == chess.WHITE else -score

    return value

# Evaluates a board based on total centipawn value of white pieces - total centipawn value of black pieces
def eval0(board: chess.Board) -> int:
    value = 0

    # piece value evaluations
    for key in PIECE_VALUES.keys():
        value += len(board.pieces(key, chess.WHITE)) * PIECE_VALUES[key]
        value -= len(board.pieces(key, chess.BLACK)) * PIECE_VALUES[key]

    # positional evaluations (it needs to take into account if anything is being attacked)
    # 63 - index for black
    pieces = board.piece_map()
    for key in pieces.keys():
        piece = pieces[key].symbol()
        if piece == 'P':
            value += PAWN_SQUARE_EVAL[key]
        elif piece == 'p':
            value -= PAWN_SQUARE_EVAL[63-key]
        elif piece == 'N':
            value += KNIGHT_SQUARE_EVAL[key]
        elif piece == 'n':
            value -= KNIGHT_SQUARE_EVAL[63-key]
        elif piece == 'B':
            value += BISHOP_SQUARE_EVAL[key]
        elif piece == 'b':
            value -= BISHOP_SQUARE_EVAL[63-key]
        elif piece == 'R':
            value += ROOK_SQUARE_EVAL[key]
        elif piece == 'r':
            value -= ROOK_SQUARE_EVAL[63-key]
        elif piece == 'Q':
            value += QUEEN_SQUARE_EVAL[key]
        elif piece == 'q':
            value -= QUEEN_SQUARE_EVAL[63-key]
        elif piece == 'K':
            value += KING_SQUARE_EVAL[key]
        else:
            value -= KING_SQUARE_EVAL[63-key]

    # evaluation of tempo distributed between the evaluation and search functions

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
    for move in board.legal_moves:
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

    for move in board.legal_moves:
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
        # @TODO max_depth parameter : GO DEPTH x
        # @TODO extention : GO DEPTH x+
        startTime = time.perf_counter()
        for depth in range(4):
            print(f"info depth {depth}")
            toMove, evaluation, totalNodes, pv = findMove(board, depth+1)
            elapsedTime = int((time.perf_counter() - startTime) * 1000) + 1
            pvString = " ".join(move.uci() for move in pv)
            nps = int(totalNodes * 1000 / elapsedTime)
            print(f"info depth {depth} score cp {evaluation} nodes {totalNodes} nps {nps} time {elapsedTime} pv {pvString}")
        board.push(toMove)
        print("bestmove", toMove)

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
