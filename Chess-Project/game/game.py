
import os
from datetime import datetime

from game.board import ChessBoard
from game.rules import ChessRules
from game.pieces import ChessPieces


class ChessGame:

    def __init__(self):
        self.chess_board = ChessBoard()
        self.rules = ChessRules(self.chess_board.board)

        self.white_turn = True
        self.move_history = []
        self.game_over = False
        self.pgn_saved = False

        self.white_name = "White"
        self.black_name = "Black"

    def set_player_name(self, color, name):

        if not isinstance(name, str):
            return

        name = name.strip()[:20]

        if not name:
            return

        if color == "white":
            self.white_name = name
        elif color == "black":
            self.black_name = name

    def current_player(self):
        return "白方" if self.white_turn else "黑方"

    def display_game(self):
        print("\n目前輪到：", self.current_player())
        self.chess_board.display()

    def get_san_piece(self, piece):

        piece_names = {
            "♔": "K", "♚": "K",
            "♕": "Q", "♛": "Q",
            "♖": "R", "♜": "R",
            "♗": "B", "♝": "B",
            "♘": "N", "♞": "N",
            "♙": "", "♟": ""
        }

        return piece_names.get(piece, "")

    def get_pgn_movetext(self, result):

        pgn_moves = []

        for i in range(0, len(self.move_history), 2):

            round_number = (i // 2) + 1
            white_move = self.move_history[i]

            if i + 1 < len(self.move_history):
                black_move = self.move_history[i + 1]
                pgn_moves.append(
                    f"{round_number}. {white_move} {black_move}"
                )
            else:
                pgn_moves.append(
                    f"{round_number}. {white_move}"
                )

        pgn_moves.append(result)

        return " ".join(pgn_moves)

    def save_pgn(self, result):

        if self.pgn_saved:
            return

        try:
            project_dir = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )

            records_dir = os.path.join(project_dir, "records")
            os.makedirs(records_dir, exist_ok=True)

            file_path = os.path.join(
                records_dir, "game_records.pgn"
            )

            game_date = datetime.now().strftime("%Y.%m.%d")

            white_name = self.white_name.replace('"', "'")
            black_name = self.black_name.replace('"', "'")

            headers = [
                '[Event "Chess Game"]',
                '[Site "Local"]',
                f'[Date "{game_date}"]',
                '[Round "1"]',
                f'[White "{white_name}"]',
                f'[Black "{black_name}"]',
                f'[Result "{result}"]'
            ]

            movetext = self.get_pgn_movetext(result)

            pgn_content = (
                "\n".join(headers)
                + "\n\n"
                + movetext
                + "\n\n"
            )

            with open(file_path, "a", encoding="utf-8") as file:
                file.write(pgn_content)

            self.pgn_saved = True

            print("\n棋譜已成功儲存！")
            print("儲存位置：", file_path)

        except OSError as error:
            print("\nPGN 儲存失敗：", error)

    # 執行棋步
    def make_move(self, start, end, promotion="Q"):

        if self.game_over:
            return False, "遊戲已經結束。"

        files = "abcdefgh"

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

        start_pos = (sr, sc)
        end_pos = (er, ec)

        board = self.chess_board.board
        piece = board[sr][sc]

        if piece == ".":
            return False, "起點沒有棋子。"

        if self.white_turn and not ChessPieces.is_white(piece):
            return False, "現在是白方回合。"

        if not self.white_turn and not ChessPieces.is_black(piece):
            return False, "現在是黑方回合。"

        # 判斷王車易位
        is_castling = (
            piece in ("♔", "♚")
            and sr == er
            and abs(ec - sc) == 2
        )

        # 判斷吃過路兵
        is_en_passant = self.rules.is_en_passant_move(
            start_pos,
            end_pos
        )

        # 判斷是否升變
        is_pawn = piece in ("♙", "♟")
        promotion_row = 0 if piece == "♙" else 7

        needs_promotion = is_pawn and er == promotion_row

        promotion = (
            promotion.upper()
            if isinstance(promotion, str)
            else ""
        )

        if needs_promotion and promotion not in ("Q", "R", "B", "N"):
            return False, "升變選擇錯誤，請選擇 Q、R、B 或 N。"

        if not self.rules.is_legal_move(start_pos, end_pos):
            return False, "不合法的移動，或移動後自己的國王會受到攻擊。"

        # 記錄被吃的棋子
        captured_piece = board[er][ec]

        if is_en_passant:
            captured_piece = board[sr][ec]

        original_piece = piece

        # SAN 記譜
        if is_castling:

            move_text = "O-O" if ec == 6 else "O-O-O"

        else:

            piece_name = self.get_san_piece(piece)
            destination = end

            if captured_piece != ".":
                if piece_name == "":
                    move_text = f"{start[0]}x{destination}"
                else:
                    move_text = f"{piece_name}x{destination}"
            else:
                move_text = f"{piece_name}{destination}"

            # 升變記譜
            if needs_promotion:
                move_text += f"={promotion}"

        # 執行移動
        board[er][ec] = piece
        board[sr][sc] = "."

        # 吃過路兵
        if is_en_passant:
            board[sr][ec] = "."

        # 升變
        if needs_promotion:

            promotion_pieces = {
                "white": {
                    "Q": "♕",
                    "R": "♖",
                    "B": "♗",
                    "N": "♘"
                },
                "black": {
                    "Q": "♛",
                    "R": "♜",
                    "B": "♝",
                    "N": "♞"
                }
            }

            color = "white" if self.white_turn else "black"

            board[er][ec] = promotion_pieces[color][promotion]

        # 王車易位：移動車
        if is_castling:

            if ec == 6:
                rook_start_col = 7
                rook_end_col = 5
            else:
                rook_start_col = 0
                rook_end_col = 3

            rook = board[sr][rook_start_col]

            board[sr][rook_end_col] = rook
            board[sr][rook_start_col] = "."

            self.rules.record_move(
                rook,
                (sr, rook_start_col),
                (sr, rook_end_col)
            )

        # 更新國王、車及吃過路兵狀態
        self.rules.record_move(
            original_piece,
            start_pos,
            end_pos
        )

        # 判斷對方是否被將死或將軍
        opponent_white = not self.white_turn

        if self.rules.is_checkmate(opponent_white):

            move_text += "#"
            self.move_history.append(move_text)

            result = "1-0" if self.white_turn else "0-1"
            winner = self.current_player()

            self.game_over = True
            self.white_turn = not self.white_turn

            self.save_pgn(result)

            return True, f"將死！{winner}獲勝！"

        if self.rules.is_in_check(opponent_white):
            move_text += "+"

        self.move_history.append(move_text)

        # 切換回合
        self.white_turn = not self.white_turn

        # 自動判斷僵局
        if self.rules.is_stalemate(self.white_turn):

            self.game_over = True

            # 和局的 PGN 結果
            self.save_pgn("1/2-1/2")

            return True, "僵局！雙方和局！"

        return True, "移動成功！"

    # 雙方同意和局時使用
    def end_draw(self):

        if self.game_over:
            return False

        self.game_over = True
        self.save_pgn("1/2-1/2")

        return True

    def display_history(self):

        print("\n==============================")
        print("          對戰紀錄")
        print("==============================")
        print(f"{'回合':<8}{'白方':<12}{'黑方':<12}")
        print("------------------------------")

        if not self.move_history:
            print("目前沒有棋步紀錄。")
            print("==============================")
            return

        for i in range(0, len(self.move_history), 2):

            round_number = (i // 2) + 1
            white_move = self.move_history[i]

            if i + 1 < len(self.move_history):
                black_move = self.move_history[i + 1]
            else:
                black_move = "--"

            print(
                f"{round_number:<8}"
                f"{white_move:<12}"
                f"{black_move:<12}"
            )

        print("==============================")

    def restart_game(self):

        self.chess_board = ChessBoard()
        self.rules = ChessRules(self.chess_board.board)

        self.white_turn = True
        self.move_history = []
        self.game_over = False
        self.pgn_saved = False

        print("遊戲已重新開始！")

    def end_game(self):

        if not self.game_over:
            self.game_over = True
            self.save_pgn("*")

        print("遊戲結束。")
