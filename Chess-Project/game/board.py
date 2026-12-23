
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

    # 顯示棋盤
    def display(self):

        print("\n")
        print("          CHESS BOARD")
        print("     +---+---+---+---+---+---+---+---+")

        for row in range(8):

            print(f"  {8 - row}  |", end="")

            for col in range(8):

                piece = self.board[row][col]

                if piece == ".":
                    symbol = " "
                else:
                    symbol = piece

                print(f" {symbol} |", end="")

            print(f"  {8 - row}")

            print("     +---+---+---+---+---+---+---+---+")

        print("       a   b   c   d   e   f   g   h")
        print("\n")
