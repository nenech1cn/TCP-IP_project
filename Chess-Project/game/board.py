
class ChessBoard:
    def __init__(self):
        self.board = [
            ["♜", "♞", "♝", "♛", "♚", "♝", "♞", "♜"],
            ["♟"] * 8,
            ["."] * 8,
            ["."] * 8,
            ["."] * 8,
            ["."] * 8,
            ["♙"] * 8,
            ["♖", "♘", "♗", "♕", "♔", "♗", "♘", "♖"]
        ]

    # 判斷騎士移動是否合法
    def is_knight_move(self, start_row, start_col, end_row, end_col):
        row_diff = abs(end_row - start_row)
        col_diff = abs(end_col - start_col)

        return (
            (row_diff == 2 and col_diff == 1) or
            (row_diff == 1 and col_diff == 2)
        )

    # 判斷小兵移動是否合法
    def is_pawn_move(self, piece, start_row, start_col,
                     end_row, end_col):

        row_diff = end_row - start_row
        col_diff = abs(end_col - start_col)

        if piece == "♙":
            direction = -1
            start_position = 6
            enemy_pieces = "♟♜♞♝♛♚"
        else:
            direction = 1
            start_position = 1
            enemy_pieces = "♙♖♘♗♕♔"

        # 直線前進
        if col_diff == 0:

            # 前方不能有棋子
            if self.board[end_row][end_col] != ".":
                return False

            # 前進一格
            if row_diff == direction:
                return True

            # 起始位置可以前進兩格
            if start_row == start_position and row_diff == 2 * direction:
                middle_row = start_row + direction

                if self.board[middle_row][start_col] == ".":
                    return True

        # 斜向吃子
        elif col_diff == 1 and row_diff == direction:
            target = self.board[end_row][end_col]

            if target in enemy_pieces:
                return True

        return False

    # 判斷城堡移動是否合法
    def is_rook_move(self, start_row, start_col, end_row, end_col):

        # 只能橫向或縱向移動
        if start_row != end_row and start_col != end_col:
            return False

        row_step = 0
        col_step = 0

        if end_row > start_row:
            row_step = 1
        elif end_row < start_row:
            row_step = -1

        if end_col > start_col:
            col_step = 1
        elif end_col < start_col:
            col_step = -1

        # 檢查中間路徑
        row = start_row + row_step
        col = start_col + col_step

        while row != end_row or col != end_col:

            if self.board[row][col] != ".":
                return False

            row += row_step
            col += col_step

        return True

    # 判斷主教移動是否合法
    def is_bishop_move(self, start_row, start_col, end_row, end_col):

        row_diff = abs(end_row - start_row)
        col_diff = abs(end_col - start_col)

        # 只能斜向移動
        if row_diff != col_diff:
            return False

        row_step = 1 if end_row > start_row else -1
        col_step = 1 if end_col > start_col else -1

        # 檢查中間路徑
        row = start_row + row_step
        col = start_col + col_step

        while row != end_row:

            if self.board[row][col] != ".":
                return False

            row += row_step
            col += col_step

        return True

    # 移動棋子
    def move_piece(self, start, end):

        files = "abcdefgh"

        # 檢查座標格式
        if not isinstance(start, str) or not isinstance(end, str):
            return False

        if len(start) != 2 or len(end) != 2:
            return False

        if start[0] not in files or end[0] not in files:
            return False

        if start[1] not in "12345678" or end[1] not in "12345678":
            return False

        # 轉換座標
        start_col = files.index(start[0])
        start_row = 8 - int(start[1])

        end_col = files.index(end[0])
        end_row = 8 - int(end[1])

        # 不可原地移動
        if start_row == end_row and start_col == end_col:
            return False

        piece = self.board[start_row][start_col]

        # 起點必須有棋子
        if piece == ".":
            return False

        # 判斷棋子種類及移動規則
        if piece in ("♘", "♞"):

            if not self.is_knight_move(
                start_row, start_col, end_row, end_col
            ):
                return False

        elif piece in ("♙", "♟"):

            if not self.is_pawn_move(
                piece, start_row, start_col,
                end_row, end_col
            ):
                return False

        elif piece in ("♖", "♜"):

            if not self.is_rook_move(
                start_row, start_col, end_row, end_col
            ):
                return False

        elif piece in ("♗", "♝"):

            if not self.is_bishop_move(
                start_row, start_col, end_row, end_col
            ):
                return False

        else:
            # 皇后及國王目前尚未實作
            return False

        # 不可吃掉自己的棋子
        target = self.board[end_row][end_col]

        white_pieces = "♙♖♘♗♕♔"
        black_pieces = "♟♜♞♝♛♚"

        if (piece in white_pieces and target in white_pieces) or \
           (piece in black_pieces and target in black_pieces):
            return False

        # 更新棋盤
        self.board[end_row][end_col] = piece
        self.board[start_row][start_col] = "."

        return True

    # 顯示棋盤
    def display(self):

        print()
        print("    a  b  c  d  e  f  g  h")
        print("  +------------------------+")

        for i, row in enumerate(self.board):
            print(f"{8 - i} |", end="")

            for piece in row:
                print(f" {piece} ", end="")

            print(f"| {8 - i}")

        print("  +------------------------+")
        print("    a  b  c  d  e  f  g  h")
        print()


# 測試棋盤
if __name__ == "__main__":

    chess = ChessBoard()

    chess.display()

    start = input("請輸入起點（例如 e2）：")
    end = input("請輸入終點（例如 e4）：")

    if chess.move_piece(start, end):
        print("\n移動成功！")
    else:
        print("\n移動失敗，請檢查座標或起點。")

    chess.display()
