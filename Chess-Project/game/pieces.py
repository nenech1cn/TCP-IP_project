
class ChessPieces:

    WHITE_PIECES = "♙♖♘♗♕♔"
    BLACK_PIECES = "♟♜♞♝♛♚"

    @staticmethod
    def is_white(piece):
        return piece in ChessPieces.WHITE_PIECES

    @staticmethod
    def is_black(piece):
        return piece in ChessPieces.BLACK_PIECES

    @staticmethod
    def is_piece(piece):
        return piece != "."

    @staticmethod
    def get_type(piece):
        piece_types = {
            "♙": "p", "♟": "p",
            "♖": "r", "♜": "r",
            "♘": "n", "♞": "n",
            "♗": "b", "♝": "b",
            "♕": "q", "♛": "q",
            "♔": "k", "♚": "k"
        }

        return piece_types.get(piece)

    @staticmethod
    def same_side(piece1, piece2):
        if piece1 == "." or piece2 == ".":
            return False

        return (
            ChessPieces.is_white(piece1)
            == ChessPieces.is_white(piece2)
        )

    @staticmethod
    def is_enemy(piece1, piece2):
        if piece1 == "." or piece2 == ".":
            return False

        return (
            ChessPieces.is_white(piece1)
            != ChessPieces.is_white(piece2)
        )
