
class ChessRules:

    def __init__(self, board):
        self.board = board

    # 判斷座標是否在棋盤內
    def in_bounds(self, row, col):
        return 0 <= row < 8 and 0 <= col < 8

    # 判斷兩格之間是否有棋子阻擋
    def path_clear(self, start, end):
        start_row, start_col = start
        end_row, end_col = end

        row_step = (end_row > start_row) - (end_row < start_row)
        col_step = (end_col > start_col) - (end_col < start_col)

        row = start_row + row_step
        col = start_col + col_step

        while (row, col) != (end_row, end_col):
            if self.board[row][col] != ".":
                return False

            row += row_step
            col += col_step

        return True

    # 判斷棋步是否合法
    def is_valid_move(self, start, end):
        start_row, start_col = start
        end_row, end_col = end

        if not self.in_bounds(start_row, start_col):
            return False

        if not self.in_bounds(end_row, end_col):
            return False

        piece = self.board[start_row][start_col]
        target = self.board[end_row][end_col]

        if piece == ".":
            return False

        if target != "." and target.isupper() == piece.isupper():
            return False

        row_diff = end_row - start_row
        col_diff = end_col - start_col

        abs_row = abs(row_diff)
        abs_col = abs(col_diff)

        piece_type = piece.lower()

        # 小兵
        if piece_type == "p":
            direction = -1 if piece.isupper() else 1
            start_line = 6 if piece.isupper() else 1

            if col_diff == 0:
                if target != ".":
                    return False

                if row_diff == direction:
                    return True

                if start_row == start_line and row_diff == 2 * direction:
                    middle_row = start_row + direction
                    return self.board[middle_row][start_col] == "."

                return False

            if abs_col == 1 and row_diff == direction:
                return target != "."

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
                (row_diff == 0 or col_diff == 0 or abs_row == abs_col)
                and self.path_clear(start, end)
            )

        # 國王
        if piece_type == "k":
            return max(abs_row, abs_col) == 1

        # 騎士
        if piece_type == "n":
            return (abs_row, abs_col) in ((1, 2), (2, 1))

        return False
