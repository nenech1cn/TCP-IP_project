
from game.board import ChessBoard
from game.rules import ChessRules
from game.pieces import ChessPieces


class ChessGame:

    def __init__(self):
        self.chess_board = ChessBoard()
        self.rules = ChessRules(self.chess_board.board)

        # True 代表白方，False 代表黑方
        self.white_turn = True

        self.move_history = []
        self.game_over = False

    # 取得目前玩家
    def current_player(self):
        if self.white_turn:
            return "白方"
        return "黑方"

    # 顯示遊戲畫面
    def display_game(self):
        print("\n目前輪到：", self.current_player())
        self.chess_board.display()

    # 執行棋步
    def make_move(self, start, end):

        if self.game_over:
            return False, "遊戲已經結束。"

        files = "abcdefgh"

        # 座標格式檢查
        if not isinstance(start, str) or not isinstance(end, str):
            return False, "座標格式錯誤。"

        if len(start) != 2 or len(end) != 2:
            return False, "請使用例如 e2 e4 的格式。"

        if start[0] not in files or end[0] not in files:
            return False, "欄位必須介於 a 到 h。"

        if start[1] not in "12345678" or end[1] not in "12345678":
            return False, "列數必須介於 1 到 8。"

        sr = 8 - int(start[1])
        sc = files.index(start[0])

        er = 8 - int(end[1])
        ec = files.index(end[0])

        piece = self.chess_board.board[sr][sc]

        # 起點必須有棋子
        if piece == ".":
            return False, "起點沒有棋子。"

        # 檢查玩家是否移動自己的棋子
        if self.white_turn and not ChessPieces.is_white(piece):
            return False, "現在是白方回合。"

        if not self.white_turn and not ChessPieces.is_black(piece):
            return False, "現在是黑方回合。"

        # 判斷棋步是否合法
        if not self.rules.is_valid_move(start, end):
            return False, "不合法的移動。"

        # 記錄棋步
        captured_piece = self.chess_board.board[er][ec]

        move_text = f"{start}-{end}"

        if captured_piece != ".":
            move_text += "x"

        self.move_history.append(move_text)

        # 更新棋盤
        self.chess_board.board[er][ec] = piece
        self.chess_board.board[sr][sc] = "."

        # 切換玩家
        self.white_turn = not self.white_turn

        return True, "移動成功！"

    # 顯示對戰紀錄
    def display_history(self):

        print("\n========== 對戰紀錄 ==========")

        if not self.move_history:
            print("目前沒有棋步紀錄。")
            return

        for i, move in enumerate(self.move_history, start=1):
            print(f"{i}. {move}")

        print("==============================")

    # 重新開始遊戲
    def restart_game(self):

        self.chess_board = ChessBoard()
        self.rules = ChessRules(self.chess_board.board)

        self.white_turn = True
        self.move_history = []
        self.game_over = False

        print("遊戲已重新開始！")

    # 結束遊戲
    def end_game(self):
        self.game_over = True
        print("遊戲結束。")
