
import socket
import threading
import json

from game.game import ChessGame


HOST = "0.0.0.0"
PORT = 5000
BUFFER_SIZE = 4096


class ChessServer:

    def __init__(self):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.clients = []
        self.lock = threading.Lock()

        self.game = ChessGame()
        self.running = True

    # 傳送 JSON 訊息
    def send_message(self, client, data):

        try:
            message = json.dumps(data, ensure_ascii=False) + "\n"
            client.sendall(message.encode("utf-8"))
            return True

        except OSError:
            return False

    # 傳送棋盤狀態
    def send_board(self, client):

        board = self.game.chess_board.board

        self.send_message(client, {
            "type": "board_update",
            "board": board,
            "current_player": self.game.current_player(),
            "history": self.game.move_history
        })

    # 傳送訊息給所有玩家
    def broadcast(self, data):

        disconnected = []

        for client in self.clients:

            if not self.send_message(client, data):
                disconnected.append(client)

        for client in disconnected:
            self.remove_client(client)

    # 移除玩家
    def remove_client(self, client):

        with self.lock:

            if client in self.clients:
                self.clients.remove(client)

                try:
                    client.close()
                except OSError:
                    pass

                print("一位玩家已離線。")

    # 處理玩家訊息
    def handle_client(self, client, address):

        print(f"玩家連線：{address}")

        buffer = ""

        try:

            while self.running:

                data = client.recv(BUFFER_SIZE)

                if not data:
                    break

                buffer += data.decode("utf-8")

                # TCP 是串流，需要以換行符號切割訊息
                while "\n" in buffer:

                    line, buffer = buffer.split("\n", 1)

                    if not line.strip():
                        continue

                    try:
                        message = json.loads(line)
                    except json.JSONDecodeError:
                        self.send_message(client, {
                            "type": "error",
                            "message": "JSON 格式錯誤。"
                        })
                        continue

                    self.process_message(client, message)

        except (OSError, UnicodeDecodeError):
            pass

        finally:
            self.remove_client(client)

    # 處理收到的資料
    def process_message(self, client, message):

        message_type = message.get("type")

        if message_type == "move":

            start = message.get("start")
            end = message.get("end")

            with self.lock:
                success, result = self.game.make_move(start, end)

                if not success:
                    self.send_message(client, {
                        "type": "move_result",
                        "success": False,
                        "message": result
                    })
                    return

                self.broadcast({
                    "type": "move_result",
                    "success": True,
                    "message": result
                })

                self.broadcast({
                    "type": "board_update",
                    "board": self.game.chess_board.board,
                    "current_player": self.game.current_player(),
                    "history": self.game.move_history
                })

        elif message_type == "restart":

            with self.lock:
                if len(self.clients) == 2:
                    self.game.restart_game()

                    self.broadcast({
                        "type": "game_status",
                        "message": "遊戲已重新開始。"
                    })

                    self.broadcast({
                        "type": "board_update",
                        "board": self.game.chess_board.board,
                        "current_player": self.game.current_player(),
                        "history": self.game.move_history
                    })

        else:
            self.send_message(client, {
                "type": "error",
                "message": "未知的訊息類型。"
            })

    # 啟動伺服器
    def start(self):

        self.server.bind((HOST, PORT))
        self.server.listen(2)

        print("==============================")
        print("      西洋棋伺服器已啟動")
        print(f"      IP：{HOST}")
        print(f"      Port：{PORT}")
        print("      等待兩位玩家連線...")
        print("==============================")

        try:

            while self.running:

                client, address = self.server.accept()

                with self.lock:

                    if len(self.clients) >= 2:
                        self.send_message(client, {
                            "type": "error",
                            "message": "遊戲人數已滿。"
                        })
                        client.close()
                        continue

                    self.clients.append(client)

                    player_number = len(self.clients)

                self.send_message(client, {
                    "type": "welcome",
                    "player": player_number,
                    "color": "white" if player_number == 1 else "black"
                })

                self.send_message(client, {
                    "type": "game_status",
                    "message": "等待另一位玩家連線。"
                    if player_number == 1
                    else "兩位玩家已連線，遊戲開始！"
                })

                if player_number == 2:
                    self.broadcast({
                        "type": "game_status",
                        "message": "兩位玩家已連線，遊戲開始！"
                    })

                    self.broadcast({
                        "type": "board_update",
                        "board": self.game.chess_board.board,
                        "current_player": self.game.current_player(),
                        "history": self.game.move_history
                    })

                thread = threading.Thread(
                    target=self.handle_client,
                    args=(client, address),
                    daemon=True
                )

                thread.start()

        except KeyboardInterrupt:
            print("\n伺服器正在關閉...")

        finally:
            self.running = False
            self.server.close()

            for client in self.clients:
                try:
                    client.close()
                except OSError:
                    pass

            print("伺服器已關閉。")


if __name__ == "__main__":

    chess_server = ChessServer()
    chess_server.start()
