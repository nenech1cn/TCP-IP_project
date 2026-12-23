
class ChessRules:

    def __init__(self, board):
        self.board = board

        self.king_moved = {
            "white": False,
            "black": False
        }

        self.rook_moved = {
            "white": {"left": False, "right": False},
            "black": {"left": False, "right": False}
        }

        # 吃過路兵的目標位置
        self.en_passant_target = None

    def is_white(self, piece):
        return piece in "♙♖♘♗♕♔"

    def is_black(self, piece):
        return piece in "♟♜♝♛♚"

    def in_bounds(self, row, col):
        return 0 <= row < 8 and 0 <= col < 8

    def path_clear(self, start, end):

        sr, sc = start
        er, ec = end

        row_step = (er > sr) - (er < sr)
        col_step = (ec > sc) - (ec < sc)

        row = sr + row_step
        col = sc + col_step

        while (row, col) != (er, ec):

            if self.board[row][col] != ".":
                return False

            row += row_step
            col += col_step

        return True

    # 記錄實際執行的棋步
    def record_move(self, piece, start, end):

        sr, sc = start
        er, ec = end

        if piece == "♔":
            self.king_moved["white"] = True

        elif piece == "♚":
            self.king_moved["black"] = True

        elif piece == "♖":
            if (sr, sc) == (7, 0):
                self.rook_moved["white"]["left"] = True
            elif (sr, sc) == (7, 7):
                self.rook_moved["white"]["right"] = True

        elif piece == "♜":
            if (sr, sc) == (0, 0):
                self.rook_moved["black"]["left"] = True
            elif (sr, sc) == (0, 7):
                self.rook_moved["black"]["right"] = True

        # 每走一步，先清除上一回合的吃過路兵機會
        self.en_passant_target = None

        # 小兵一次前進兩格，設定吃過路兵目標
        if piece in ("♙", "♟") and abs(er - sr) == 2:
            middle_row = (sr + er) // 2
            self.en_passant_target = (middle_row, sc)

    # 判斷指定位置是否受到攻擊
    def is_square_attacked(self, row, col, by_white):

        target = (row, col)

        for r in range(8):
            for c in range(8):

                piece = self.board[r][c]

                if piece == ".":
                    continue

                if by_white and not self.is_white(piece):
                    continue

                if not by_white and not self.is_black(piece):
                    continue

                piece_types = {
                    "♙": "p", "♟": "p",
                    "♖": "r", "♜": "r",
                    "♘": "n", "♞": "n",
                    "♗": "b", "♝": "b",
                    "♕": "q", "♛": "q",
                    "♔": "k", "♚": "k"
                }

                piece_type = piece_types.get(piece)

                row_diff = row - r
                col_diff = col - c

                abs_row = abs(row_diff)
                abs_col = abs(col_diff)

                if piece_type == "p":

                    direction = -1 if self.is_white(piece) else 1

                    if row_diff == direction and abs_col == 1:
                        return True

                elif piece_type == "n":

                    if (abs_row, abs_col) in ((1, 2), (2, 1)):
                        return True

                elif piece_type == "k":

                    if max(abs_row, abs_col) == 1:
                        return True

                elif piece_type == "r":

                    if (
                        (row_diff == 0 or col_diff == 0)
                        and (row_diff != 0 or col_diff != 0)
                        and self.path_clear((r, c), target)
                    ):
                        return True

                elif piece_type == "b":

                    if (
                        abs_row == abs_col
                        and self.path_clear((r, c), target)
                    ):
                        return True

                elif piece_type == "q":

                    if (
                        (
                            row_diff == 0
                            or col_diff == 0
                            or abs_row == abs_col
                        )
                        and (row_diff != 0 or col_diff != 0)
                        and self.path_clear((r, c), target)
                    ):
                        return True

        return False

    # 判斷國王是否被將軍
    def is_in_check(self, white):

        king = "♔" if white else "♚"
        king_position = None

        for row in range(8):
            for col in range(8):

                if self.board[row][col] == king:
                    king_position = (row, col)
                    break

            if king_position is not None:
                break

        if king_position is None:
            return True

        return self.is_square_attacked(
            king_position[0],
            king_position[1],
            not white
        )

    # 判斷王車易位
    def is_castling_move(self, start, end):

        sr, sc = start
        er, ec = end

        piece = self.board[sr][sc]

        if piece not in ("♔", "♚"):
            return False

        white = piece == "♔"
        home_row = 7 if white else 0
        color = "white" if white else "black"

        if sr != home_row or sc != 4 or er != home_row:
            return False

        if ec == 6:
            side = "right"
            rook_col = 7
            empty_cols = [5, 6]
            safe_cols = [4, 5, 6]

        elif ec == 2:
            side = "left"
            rook_col = 0
            empty_cols = [1, 2, 3]
            safe_cols = [4, 3, 2]

        else:
            return False

        if self.king_moved[color]:
            return False

        if self.rook_moved[color][side]:
            return False

        expected_rook = "♖" if white else "♜"

        if self.board[home_row][rook_col] != expected_rook:
            return False

        for col in empty_cols:

            if self.board[home_row][col] != ".":
                return False

        if self.is_in_check(white):
            return False

        for col in safe_cols:

            if self.is_square_attacked(
                home_row,
                col,
                not white
            ):
                return False

        return True

    # 判斷是否為吃過路兵
    def is_en_passant_move(self, start, end):

        sr, sc = start
        er, ec = end

        piece = self.board[sr][sc]

        if piece not in ("♙", "♟"):
            return False

        if self.en_passant_target != end:
            return False

        direction = -1 if self.is_white(piece) else 1

        if er - sr != direction:
            return False

        if abs(ec - sc) != 1:
            return False

        if self.board[er][ec] != ".":
            return False

        captured_piece = self.board[sr][ec]

        if self.is_white(piece):
            return captured_piece == "♟"

        return captured_piece == "♙"

    # 基本移動規則
    def is_valid_move(self, start, end):

        sr, sc = start
        er, ec = end

        if not self.in_bounds(sr, sc):
            return False

        if not self.in_bounds(er, ec):
            return False

        if start == end:
            return False

        piece = self.board[sr][sc]
        target = self.board[er][ec]

        if piece == ".":
            return False

        if target != ".":

            if self.is_white(piece) == self.is_white(target):
                return False

            if target in ("♔", "♚"):
                return False

        row_diff = er - sr
        col_diff = ec - sc

        abs_row = abs(row_diff)
        abs_col = abs(col_diff)

        piece_types = {
            "♙": "p", "♟": "p",
            "♖": "r", "♜": "r",
            "♘": "n", "♞": "n",
            "♗": "b", "♝": "b",
            "♕": "q", "♛": "q",
            "♔": "k", "♚": "k"
        }

        piece_type = piece_types.get(piece)

        # 小兵
        if piece_type == "p":

            direction = -1 if self.is_white(piece) else 1
            start_line = 6 if self.is_white(piece) else 1

            if col_diff == 0:

                if target != ".":
                    return False

                if row_diff == direction:
                    return True

                if (
                    sr == start_line
                    and row_diff == 2 * direction
                ):
                    middle_row = sr + direction
                    return self.board[middle_row][sc] == "."

                return False

            if abs_col == 1 and row_diff == direction:

                if target != ".":
                    return True

                return self.is_en_passant_move(start, end)

            return False

        # 城堡
        if piece_type == "r":
            return (
                (row_diff == 0 or col_diff == 0)
                and self.path_clear(start, end)
            )

        # 主教
        if piece_type == "b":
            return (
                abs_row == abs_col
                and self.path_clear(start, end)
            )

        # 皇后
        if piece_type == "q":
            return (
                (
                    row_diff == 0
                    or col_diff == 0
                    or abs_row == abs_col
                )
                and self.path_clear(start, end)
            )

        # 國王
        if piece_type == "k":
            return max(abs_row, abs_col) == 1

        # 騎士
        if piece_type == "n":
            return (abs_row, abs_col) in ((1, 2), (2, 1))

        return False

    # 模擬棋步，判斷國王是否安全

    def is_king_safe(self, start, end):

        sr, sc = start
        er, ec = end

        piece = self.board[sr][sc]
        captured = self.board[er][ec]

        if piece == ".":
            return False

        white = self.is_white(piece)
        en_passant = self.is_en_passant_move(start, end)

        captured_row = sr
        captured_col = ec

        if en_passant:
            captured = self.board[captured_row][captured_col]
            self.board[captured_row][captured_col] = "."

        self.board[er][ec] = piece
        self.board[sr][sc] = "."

        safe = not self.is_in_check(white)

        self.board[sr][sc] = piece
        self.board[er][ec] = captured if en_passant else captured
        if en_passant:
            self.board[er][ec] = "."
            self.board[captured_row][captured_col] = captured

        return safe

    # 完整合法棋步判斷
    def is_legal_move(self, start, end):

        # 一般棋步
        if not self.is_castling_move(start, end):

            if not self.is_valid_move(start, end):
                return False

            return self.is_king_safe(start, end)

        # 王車易位安全檢查
        sr, sc = start
        er, ec = end

        piece = self.board[sr][sc]

        if piece not in ("♔", "♚"):
            return False

        white = piece == "♔"

        rook_start_col = 7 if ec == 6 else 0
        rook_end_col = 5 if ec == 6 else 3

        rook = self.board[sr][rook_start_col]

        # 暫時模擬國王與城堡移動
        self.board[er][ec] = piece
        self.board[sr][sc] = "."

        self.board[sr][rook_end_col] = rook
        self.board[sr][rook_start_col] = "."

        safe = not self.is_in_check(white)

        # 還原棋盤
        self.board[sr][sc] = piece
        self.board[er][ec] = "."

        self.board[sr][rook_start_col] = rook
        self.board[sr][rook_end_col] = "."

        return safe

    # 判斷指定玩家是否還有合法棋步
    def has_legal_moves(self, white):

        for row in range(8):
            for col in range(8):

                piece = self.board[row][col]

                if piece == ".":
                    continue

                if white and not self.is_white(piece):
                    continue

                if not white and not self.is_black(piece):
                    continue

                for end_row in range(8):
                    for end_col in range(8):

                        if self.is_legal_move(
                            (row, col),
                            (end_row, end_col)
                        ):
                            return True

        return False

    # 判斷是否將死
    def is_checkmate(self, white):

        if not self.is_in_check(white):
            return False

        return not self.has_legal_moves(white)
    
        # 判斷是否僵局
    def is_stalemate(self, white):

        # 如果國王正在被將軍，就不是僵局
        if self.is_in_check(white):
            return False

        # 沒有任何合法棋步，就是僵局
        return not self.has_legal_moves(white)
