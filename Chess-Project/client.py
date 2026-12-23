
import socket
import threading
import json


PORT = 5000
BUFFER_SIZE = 4096


class ChessClient:

    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.running = True
        self.game_over = False

        self.player_color = None
        self.player_name = None

        self.board = None
        self.current_player = None
        self.move_history = []

        self.send_lock = threading.Lock()
        self.display_lock = threading.Lock()

    # 將玩家顏色轉成中文
    def color_name(self, color):

        if color in ("white", "白方"):
            return "白方"

        elif color in ("black", "黑方"):
            return "黑方"

        elif color == "和局":
            return "和局"

        return "未知"

    # 判斷是否輪到自己
    def is_my_turn(self):

        if self.game_over:
            return False

        if self.player_color is None or self.current_player is None:
            return False

        player = self.color_name(self.player_color)
        current = self.color_name(self.current_player)

        return player == current

    # 傳送 JSON 訊息
    def send_message(self, data):

        try:
            message = json.dumps(data, ensure_ascii=False) + "\n"

            with self.send_lock:
                self.client.sendall(message.encode("utf-8"))

            return True

        except OSError:
            print("\n無法傳送訊息，連線可能已中斷。")
            self.running = False
            return False

    # 顯示完整對戰紀錄
    def display_history(self):

        print("\n========== 對戰紀錄 ==========")
        print(f"{'回合':<8}{'白方':<12}{'黑方':<12}")
        print("------------------------------")

        if not self.move_history:
            print("目前沒有棋步紀錄。")

        else:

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

    # 顯示棋盤
    def display_board(self):

        if self.board is None:
            return

        with self.display_lock:

            print("\n========== 西洋棋棋盤 ==========")

            print(
                f"你的身分：{self.color_name(self.player_color)}"
            )

            print(f"玩家名稱：{self.player_name}")
            print(f"目前回合：{self.color_name(self.current_player)}")

            if self.game_over:
                print("遊戲已結束。")

            elif self.is_my_turn():
                print("輪到你了，可以開始下棋！")

            else:
                print("現在是對方的回合，請等待。")

            print("\n    a  b  c  d  e  f  g  h")
            print("  +------------------------+")

            for i, row in enumerate(self.board):

                print(f"{8 - i} |", end="")

                for piece in row:
                    print(f" {piece} ", end="")

                print(f"| {8 - i}")

            print("  +------------------------+")
            print("    a  b  c  d  e  f  g  h")

            self.display_history()

            print("================================")

    # 處理收到的訊息
    def handle_message(self, message):

        message_type = message.get("type")

        if message_type == "welcome":

            self.player_color = message.get("color")

            self.player_name = message.get(
                "name",
                self.player_name
            )

            print("\n==============================")
            print("          連線成功")
            print("==============================")
            print(f"玩家名稱：{self.player_name}")
            print(f"你的身分：{self.color_name(self.player_color)}")
            print("==============================")

        elif message_type == "name_update":

            self.player_name = message.get(
                "name",
                self.player_name
            )

            print(
                f"\n[玩家名稱] 已設定為：{self.player_name}"
            )

        elif message_type == "game_status":

            status_message = message.get("message", "")

            print("\n[遊戲訊息]", status_message)

            if "重新開始" in status_message:
                self.game_over = False

        elif message_type == "move_result":

            print(
                "\n[棋步結果]",
                message.get("message", "")
            )

        elif message_type == "draw_result":

            print(
                "\n[和局訊息]",
                message.get("message", "")
            )

        elif message_type == "draw_offer":

            print("\n==============================")
            print("          和局提議")
            print("==============================")
            print(message.get("message", "對手提出和局。"))
            print("請輸入 accept 接受，或 reject 拒絕。")
            print("==============================")

        elif message_type == "board_update":

            self.board = message.get("board")
            self.current_player = message.get("current_player")
            self.move_history = message.get("history", [])

            self.display_board()

        elif message_type == "game_over":

            self.game_over = True

            winner = message.get("winner", "未知")

            result_message = message.get(
                "message",
                f"{winner}獲勝！"
            )

            print("\n")
            print("==============================")
            print("          遊戲結束")
            print(f"        {result_message}")
            print("==============================")

            self.display_history()

            print("\n遊戲已結束！")
            print("輸入 restart 重新開始，或輸入 quit 離開。")

        elif message_type == "error":

            print("\n[伺服器錯誤]", message.get("message"))

    # 接收伺服器訊息
    def receive_messages(self):

        buffer = ""

        try:

            while self.running:

                data = self.client.recv(BUFFER_SIZE)

                if not data:
                    break

                buffer += data.decode("utf-8")

                while "\n" in buffer:

                    line, buffer = buffer.split("\n", 1)

                    if not line.strip():
                        continue

                    try:
                        message = json.loads(line)

                        if isinstance(message, dict):
                            self.handle_message(message)

                    except json.JSONDecodeError:
                        print("\n收到無法解析的資料。")

        except (OSError, UnicodeDecodeError):
            pass

        finally:
            self.running = False
            print("\n與伺服器的連線已中斷。")

    # 判斷是否需要升變
    def get_promotion_choice(self, start, end):

        if self.board is None:
            return "Q"

        files = "abcdefgh"

        sr = 8 - int(start[1])
        sc = files.index(start[0])
        er = 8 - int(end[1])

        piece = self.board[sr][sc]

        is_white_pawn = piece == "♙" and er == 0
        is_black_pawn = piece == "♟" and er == 7

        if not (is_white_pawn or is_black_pawn):
            return "Q"

        print("\n========== 小兵升變 ==========")
        print("Q：皇后")
        print("R：城堡")
        print("B：主教")
        print("N：騎士")
        print("==============================")

        while True:

            choice = input("請選擇升變棋子（Q/R/B/N）：").strip().upper()

            if choice in ("Q", "R", "B", "N"):
                return choice

            print("輸入錯誤，請輸入 Q、R、B 或 N。")

    # 玩家輸入
    def input_move(self):

        while self.running:

            try:

                command = input(
                    "\n請輸入棋步（例如 e2 e4），"
                    "draw 提出和局，accept 接受，reject 拒絕，"
                    "restart 重新開始，quit 離開："
                ).strip().lower()

            except (EOFError, KeyboardInterrupt):
                command = "quit"

            if command == "quit":

                self.running = False
                break

            elif command == "restart":

                self.send_message({
                    "type": "restart"
                })

                continue

            # 提出和局
            elif command == "draw":

                if self.game_over:
                    print("遊戲已結束，無法提出和局。")
                    continue

                self.send_message({
                    "type": "draw_offer"
                })

                continue

            # 接受和局
            elif command == "accept":

                if self.game_over:
                    print("遊戲已結束。")
                    continue

                self.send_message({
                    "type": "draw_response",
                    "action": "accept"
                })

                continue

            # 拒絕和局
            elif command == "reject":

                if self.game_over:
                    print("遊戲已結束。")
                    continue

                self.send_message({
                    "type": "draw_response",
                    "action": "reject"
                })

                continue

            if self.game_over:
                print("遊戲已結束，請輸入 restart 重新開始。")
                continue

            if self.board is None:
                print("棋盤尚未準備完成，請稍候。")
                continue

            if not self.is_my_turn():
                print("現在不是你的回合，請等待對方下棋。")
                continue

            parts = command.split()

            if len(parts) != 2:
                print("格式錯誤，請輸入例如：e2 e4")
                continue

            start, end = parts

            if (
                len(start) != 2
                or len(end) != 2
                or start[0] not in "abcdefgh"
                or end[0] not in "abcdefgh"
                or start[1] not in "12345678"
                or end[1] not in "12345678"
            ):
                print("座標錯誤，請輸入例如：e2 e4")
                continue

            promotion = self.get_promotion_choice(start, end)

            self.send_message({
                "type": "move",
                "start": start,
                "end": end,
                "promotion": promotion
            })

        self.close()

    # 連線伺服器
    def connect(self):

        self.player_name = input("請輸入你的玩家名稱：").strip()

        if not self.player_name:
            self.player_name = "Player"

        if len(self.player_name) > 20:
            self.player_name = self.player_name[:20]

        server_ip = input("請輸入伺服器 IP 位址：").strip()

        try:

            self.client.connect((server_ip, PORT))

            print("\n已成功連接伺服器！")

            self.send_message({
                "type": "set_name",
                "name": self.player_name
            })

            receive_thread = threading.Thread(
                target=self.receive_messages,
                daemon=True
            )

            receive_thread.start()

            self.input_move()

        except ConnectionRefusedError:
            print("\n連線失敗，伺服器可能尚未啟動。")

        except OSError as error:
            print("\n連線發生錯誤：", error)

        finally:
            self.close()

    # 關閉連線
    def close(self):

        self.running = False

        try:
            self.client.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        try:
            self.client.close()
        except OSError:
            pass


if __name__ == "__main__":

    chess_client = ChessClient()
    chess_client.connect()
