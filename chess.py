import copy

PIECE_SYMBOLS = {
    'r': '♜', 'n': '♞', 'b': '♝', 'q': '♛', 'k': '♚', 'p': '♟',
    'R': '♖', 'N': '♘', 'B': '♗', 'Q': '♕', 'K': '♔', 'P': '♙', '.': '.'
}

PIECE_VALUES = {'K': 900, 'Q': 90, 'R': 50, 'B': 30, 'N': 30, 'P': 10,
                'k': -900, 'q': -90, 'r': -50, 'b': -30, 'n': -30, 'p': -10}

def create_board():
    return [
        list("rnbqkbnr"),
        list("pppppppp"),
        list("........"),
        list("........"),
        list("........"),
        list("........"),
        list("PPPPPPPP"),
        list("RNBQKBNR"),
    ]

def print_board(board):
    print("    A B C D E F G H")
    for idx, row in enumerate(board):
        print(f"{8 - idx}  ", end='')
        for piece in row:
            print(PIECE_SYMBOLS.get(piece, piece), end=' ')
        print(f" {8 - idx}")
    print("    A B C D E F G H\n")

def get_piece_color(piece):
    if piece == '.':
        return None
    return 'white' if piece.isupper() else 'black'

def is_valid(x, y):
    return 0 <= x < 8 and 0 <= y < 8

def generate_moves(board, x, y, check_legal=True):
    moves = []
    piece = board[x][y]
    color = get_piece_color(piece)

    def add_move(nx, ny):
        if is_valid(nx, ny) and get_piece_color(board[nx][ny]) != color:
            if check_legal:
                temp_board = copy.deepcopy(board)
                temp_board[nx][ny] = temp_board[x][y]
                temp_board[x][y] = '.'
                if not is_king_in_check(temp_board, color):
                    moves.append((nx, ny))
            else:
                moves.append((nx, ny))

    def add_dir(dxs, dys, repeat):
        for dx, dy in zip(dxs, dys):
            nx, ny = x + dx, y + dy
            while is_valid(nx, ny):
                if board[nx][ny] == '.':
                    add_move(nx, ny)
                else:
                    if get_piece_color(board[nx][ny]) != color:
                        add_move(nx, ny)
                    break
                if not repeat:
                    break
                nx += dx
                ny += dy

    if piece.lower() == 'p':
        direction = -1 if color == 'white' else 1
        if is_valid(x + direction, y) and board[x + direction][y] == '.':
            add_move(x + direction, y)
            start_row = 6 if color == 'white' else 1
            if x == start_row and board[x + 2 * direction][y] == '.':
                add_move(x + 2 * direction, y)
        for dy in [-1, 1]:
            if is_valid(x + direction, y + dy):
                target = board[x + direction][y + dy]
                if target != '.' and get_piece_color(target) != color:
                    add_move(x + direction, y + dy)

    elif piece.lower() == 'r':
        add_dir([1, -1, 0, 0], [0, 0, 1, -1], True)
    elif piece.lower() == 'b':
        add_dir([1, -1, 1, -1], [1, -1, -1, 1], True)
    elif piece.lower() == 'q':
        add_dir([1, -1, 0, 0, 1, 1, -1, -1], [0, 0, 1, -1, 1, -1, 1, -1], True)
    elif piece.lower() == 'n':
        for dx, dy in [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]:
            add_move(x + dx, y + dy)
    elif piece.lower() == 'k':
        add_dir([1, -1, 0, 0, 1, 1, -1, -1], [0, 0, 1, -1, 1, -1, 1, -1], False)

    return moves

def is_king_in_check(board, color):
    king_pos = None
    for i in range(8):
        for j in range(8):
            piece = board[i][j]
            if piece.lower() == 'k' and get_piece_color(piece) == color:
                king_pos = (i, j)
                break
        if king_pos:
            break
    if not king_pos:
        return False
    for i in range(8):
        for j in range(8):
            piece = board[i][j]
            if piece != '.' and get_piece_color(piece) != color:
                if king_pos in generate_moves(board, i, j, check_legal=False):
                    return True
    return False

def evaluate(board):
    score = 0
    for i in range(8):
        for j in range(8):
            piece = board[i][j]
            score += PIECE_VALUES.get(piece, 0)
            if piece.lower() == 'p':
                bonus = (7 - i if piece == 'P' else i) * 0.5
                score += bonus
            elif piece.lower() == 'n':
                centrality = (3.5 - abs(3.5 - j)) + (3.5 - abs(3.5 - i))
                score += centrality * 0.3 if piece.isupper() else -centrality * 0.3
    return score

def minimax(board, depth, alpha, beta, maximizing):
    if depth == 0:
        return evaluate(board), None
    color = 'white' if maximizing else 'black'
    best_move = None
    moves = []
    for i in range(8):
        for j in range(8):
            if get_piece_color(board[i][j]) == color:
                for move in generate_moves(board, i, j):
                    moves.append(((i, j), move))
    moves.sort(key=lambda m: -PIECE_VALUES.get(board[m[1][0]][m[1][1]], 0))
    if not moves:
        if is_king_in_check(board, color):
            return (-9999 if maximizing else 9999), None
        else:
            return 0, None
    if maximizing:
        max_eval = float('-inf')
        for (x1, y1), (x2, y2) in moves:
            temp = copy.deepcopy(board)
            temp[x2][y2] = temp[x1][y1]
            temp[x1][y1] = '.'
            eval, _ = minimax(temp, depth - 1, alpha, beta, False)
            if eval > max_eval:
                max_eval = eval
                best_move = ((x1, y1), (x2, y2))
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval, best_move
    else:
        min_eval = float('inf')
        for (x1, y1), (x2, y2) in moves:
            temp = copy.deepcopy(board)
            temp[x2][y2] = temp[x1][y1]
            temp[x1][y1] = '.'
            eval, _ = minimax(temp, depth - 1, alpha, beta, True)
            if eval < min_eval:
                min_eval = eval
                best_move = ((x1, y1), (x2, y2))
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval, best_move

def human_move(board):
    move = input("Enter your move (e.g., 'e2 to e4'): ").lower().split(" to ")
    if len(move) != 2:
        print("Invalid format.")
        return None
    try:
        sx, sy = 8 - int(move[0][1]), ord(move[0][0]) - 97
        ex, ey = 8 - int(move[1][1]), ord(move[1][0]) - 97
    except:
        print("Invalid coordinates.")
        return None
    if is_valid(sx, sy) and is_valid(ex, ey):
        if get_piece_color(board[sx][sy]) != 'white':
            print("That's not your piece.")
            return None
        if (ex, ey) in generate_moves(board, sx, sy):
            return (sx, sy), (ex, ey)
        else:
            print("Invalid move for that piece.")
    return None

def play_game():
    board = create_board()
    print_board(board)
    turn = 'white'
    while True:
        if turn == 'white':
            move = None
            while move is None:
                move = human_move(board)
        else:
            print("AI is thinking...")
            _, move = minimax(board, 3, float('-inf'), float('inf'), False)
            if move is None:
                print("Checkmate! White wins!")
                break
        if move is None:
            print("Stalemate!")
            break
        (x1, y1), (x2, y2) = move
        board[x2][y2], board[x1][y1] = board[x1][y1], '.'
        print_board(board)
        opponent = 'black' if turn == 'white' else 'white'
        if is_king_in_check(board, opponent):
            has_moves = any(
                generate_moves(board, i, j)
                for i in range(8)
                for j in range(8)
                if get_piece_color(board[i][j]) == opponent
            )
            print(f"{opponent.capitalize()} is in check!")
            if not has_moves:
                print(f"Checkmate! {turn.capitalize()} wins!")
                break
        else:
            has_moves = any(
                generate_moves(board, i, j)
                for i in range(8)
                for j in range(8)
                if get_piece_color(board[i][j]) == opponent
            )
            if not has_moves:
                print("Stalemate!")
                break
        turn = opponent

play_game()
