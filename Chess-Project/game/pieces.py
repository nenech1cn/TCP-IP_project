
class ChessPieces:

    # 判斷是否為白方棋子
    @staticmethod
    def is_white(piece):
        return piece != "." and piece.isupper()

    # 判斷是否為黑方棋子
    @staticmethod
    def is_black(piece):
        return piece != "." and piece.islower()

    # 判斷是否為棋子
    @staticmethod
    def is_piece(piece):
        return piece != "."

    # 取得棋子種類
    @staticmethod
    def get_type(piece):
        if piece == ".":
            return None

        return piece.lower()

    # 判斷是否為同一方棋子
    @staticmethod
    def same_side(piece1, piece2):
        if piece1 == "." or piece2 == ".":
            return False

        return piece1.isupper() == piece2.isupper()

    # 判斷是否為敵方棋子
    @staticmethod
    def is_enemy(piece1, piece2):
        if piece1 == "." or piece2 == ".":
            return False

        return piece1.isupper() != piece2.isupper()
