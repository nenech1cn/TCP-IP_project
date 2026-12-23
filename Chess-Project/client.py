
import socket
import threading
import json


PORT = 5000
BUFFER_SIZE = 4096


class ChessClient:

    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.running = True
        self.player_color = None
        self.board = None
        self.current_player = None
        self.move_history = []

        self.send_lock = threading.Lock()
        self.display_lock = threading.Lock()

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

    # 顯示棋盤
    def display_board(self):

        if self.board is None:
            return

        with self.display_lock:

            print("\n========== 西洋棋棋盤 ==========")
            print("    a  b  c  d  e  f  g  h")
            print("  +------------------------+")

            for i, row in enumerate(self.board):
                print(f"{8 - i} |", end="")

                for piece in row:
                    print(f" {piece} ", end="")

                print(f"| {8 - i}")

            print("  +------------------------+")
            print("    a  b  c  d  e  f  g  h")

            print("\n目前回合：", self.current_player)

            if self.move_history:
                print("最近棋步：", self.move_history[-1])

            print("================================")

    # 處理收到的訊息
    def handle_message(self, message):

        message_type = message.get("type")

        if message_type == "welcome":

            self.player_color = message.get("color")

            color_name = "白方" if self.player_color == "white" else "黑方"

            print(f"\n你是：{color_name}")

        elif message_type == "game_status":

            print("\n[遊戲訊息]", message.get("message"))

        elif message_type == "move_result":

            if message.get("success"):
                print("\n[棋步結果] 移動成功！")
            else:
                print("\n[棋步結果]", message.get("message"))

        elif message_type == "board_update":

            self.board = message.get("board")
            self.current_player = message.get("current_player")
            self.move_history = message.get("history", [])

            self.display_board()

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

                # 依照換行符號分割 JSON 訊息
                while "\n" in buffer:

                    line, buffer = buffer.split("\n", 1)

                    if not line.strip():
                        continue

                    try:
                        message = json.loads(line)
                        self.handle_message(message)

                    except json.JSONDecodeError:
                        print("\n收到無法解析的資料。")

        except (OSError, UnicodeDecodeError):
            pass

        finally:
            self.running = False
            print("\n與伺服器的連線已中斷。")

    # 玩家輸入棋步
    def input_move(self):

        while self.running:

            try:
                command = input(
                    "\n請輸入棋步（例如 e2 e4），"
                    "輸入 restart 重新開始，輸入 quit 離開："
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

            else:

                parts = command.split()

                if len(parts) != 2:
                    print("格式錯誤，請輸入例如：e2 e4")
                    continue

                start, end = parts

                self.send_message({
                    "type": "move",
                    "start": start,
                    "end": end
                })

        self.close()

    # 連線伺服器
    def connect(self):

        server_ip = input("請輸入伺服器 IP 位址：").strip()

        try:

            self.client.connect((server_ip, PORT))

            print("\n已成功連接伺服器！")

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
