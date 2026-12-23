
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
        self.player_colors = {}
        self.player_names = {}

        self.lock = threading.RLock()

        self.game = ChessGame()
        self.running = True

        # 記錄目前提出和局的玩家
        self.pending_draw_offer = None

    # 傳送 JSON 訊息
    def send_message(self, client, data):

        try:
            message = json.dumps(data, ensure_ascii=False) + "\n"
            client.sendall(message.encode("utf-8"))
            return True

        except OSError as error:
            print(f"訊息傳送失敗：{error}")
            return False

    # 傳送訊息給所有玩家
    def broadcast(self, data):

        disconnected = []

        with self.lock:

            print(f"\n[廣播] 訊息類型：{data.get('type')}")

            for client in list(self.clients):

                player_color = self.player_colors.get(
                    client, "未知玩家"
                )

                print(f"[傳送] 目標玩家：{player_color}")

                if self.send_message(client, data):
                    print(f"[成功] {player_color} 已送出訊息")
                else:
                    print(f"[失敗] {player_color} 傳送失敗")
                    disconnected.append(client)

            for client in disconnected:
                self.remove_client(client)

    # 移除玩家並通知另一位玩家
    def remove_client(self, client):

        with self.lock:

            if client not in self.clients:
                return

            had_two_players = len(self.clients) == 2

            player_color = self.player_colors.get(client)
            player_name = self.player_names.get(
                client, "未知玩家"
            )

            self.clients.remove(client)
            self.player_colors.pop(client, None)
            self.player_names.pop(client, None)

            # 清除尚未回覆的和局提議
            if self.pending_draw_offer == client:
                self.pending_draw_offer = None

            try:
                client.close()
            except OSError:
                pass

            print(
                f"\n玩家離線：{player_name}（{player_color}）"
            )

            if had_two_players and self.clients:

                opponent = self.clients[0]

                opponent_color = self.player_colors.get(
                    opponent
                )

                winner = (
                    "白方" if opponent_color == "white"
                    else "黑方"
                )

                self.game.game_over = True

                print("正在通知另一位玩家：對手已離線")

                success = self.send_message(opponent, {
                    "type": "game_over",
                    "winner": winner,
                    "reason": "opponent_disconnected",
                    "message": (
                        f"對手（{player_name}）已離線，"
                        f"遊戲結束！{winner}獲勝！"
                    )
                })

                if success:
                    print("已成功通知另一位玩家。")
                else:
                    print("通知另一位玩家失敗。")

    # 傳送棋盤狀態
    def send_board(self, client):

        self.send_message(client, {
            "type": "board_update",
            "board": self.game.chess_board.board,
            "current_player": self.game.current_player(),
            "history": self.game.move_history
        })

    # 提出和局
    def offer_draw(self, client):

        if len(self.clients) != 2:

            self.send_message(client, {
                "type": "draw_result",
                "success": False,
                "message": "等待兩位玩家連線後才能提出和局。"
            })

            return

        if self.game.game_over:

            self.send_message(client, {
                "type": "draw_result",
                "success": False,
                "message": "遊戲已經結束。"
            })

            return

        if self.pending_draw_offer is not None:

            self.send_message(client, {
                "type": "draw_result",
                "success": False,
                "message": "目前已有一項和局提議尚未處理。"
            })

            return

        self.pending_draw_offer = client

        player_name = self.player_names.get(
            client, "對手"
        )

        opponent = next(
            player for player in self.clients
            if player != client
        )

        self.send_message(client, {
            "type": "draw_result",
            "success": True,
            "message": "已向對手提出和局。"
        })

        self.send_message(opponent, {
            "type": "draw_offer",
            "name": player_name,
            "message": (
                f"{player_name} 提出和局，"
                "輸入 accept 接受，或輸入 reject 拒絕。"
            )
        })

        print(f"\n{player_name} 提出和局。")

    # 回覆和局提議
    def respond_draw(self, client, action):

        if self.pending_draw_offer is None:

            self.send_message(client, {
                "type": "draw_result",
                "success": False,
                "message": "目前沒有待回覆的和局提議。"
            })

            return

        if client == self.pending_draw_offer:

            self.send_message(client, {
                "type": "draw_result",
                "success": False,
                "message": "不能回覆自己提出的和局。"
            })

            return

        if action not in ("accept", "reject"):

            self.send_message(client, {
                "type": "draw_result",
                "success": False,
                "message": "回覆格式錯誤。"
            })

            return

        proposer = self.pending_draw_offer
        self.pending_draw_offer = None

        if action == "accept":

            self.game.end_draw()

            print("\n雙方同意和局！")

            self.broadcast({
                "type": "game_over",
                "winner": "和局",
                "reason": "agreement",
                "message": "雙方同意和局！遊戲結束！"
            })

        else:

            print("\n和局提議遭到拒絕。")

            self.broadcast({
                "type": "draw_result",
                "success": True,
                "message": "對方拒絕和局，遊戲繼續！"
            })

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

        if not isinstance(message, dict):

            self.send_message(client, {
                "type": "error",
                "message": "訊息格式錯誤。"
            })

            return

        message_type = message.get("type")

        with self.lock:

            if client not in self.player_colors:
                return

            player_color = self.player_colors[client]

            # 設定玩家名稱
            if message_type == "set_name":

                player_name = message.get("name", "")

                if not isinstance(player_name, str):
                    player_name = ""

                player_name = player_name.strip()

                if not player_name:
                    player_name = (
                        "白方" if player_color == "white" else "黑方"
                    )

                player_name = player_name[:20]

                self.player_names[client] = player_name

                self.game.set_player_name(
                    player_color,
                    player_name
                )

                print(
                    f"\n玩家名稱設定完成："
                    f"{player_color} - {player_name}"
                )

                self.send_message(client, {
                    "type": "name_update",
                    "name": player_name,
                    "color": player_color
                })

                self.broadcast({
                    "type": "game_status",
                    "message": (
                        f"{self.color_name(player_color)}玩家名稱："
                        f"{player_name}"
                    )
                })

            # 提出和局
            elif message_type == "draw_offer":

                self.offer_draw(client)

            # 回覆和局
            elif message_type == "draw_response":

                action = message.get("action")
                self.respond_draw(client, action)

            # 棋步處理
            elif message_type == "move":

                if len(self.clients) != 2:

                    self.send_message(client, {
                        "type": "move_result",
                        "success": False,
                        "message": "等待兩位玩家連線後才能開始遊戲。"
                    })

                    return

                if self.game.game_over:

                    self.send_message(client, {
                        "type": "move_result",
                        "success": False,
                        "message": "遊戲已經結束，請重新開始。"
                    })

                    return

                current_color = (
                    "white" if self.game.white_turn else "black"
                )

                if player_color != current_color:

                    self.send_message(client, {
                        "type": "move_result",
                        "success": False,
                        "message": "現在不是你的回合，不能移動棋子。"
                    })

                    return

                start = message.get("start")
                end = message.get("end")
                promotion = message.get("promotion", "Q")

                success, result = self.game.make_move(
                    start,
                    end,
                    promotion
                )

                if not success:

                    self.send_message(client, {
                        "type": "move_result",
                        "success": False,
                        "message": result
                    })

                    return

                # 有人走棋時，取消尚未回覆的和局提議
                if self.pending_draw_offer is not None:

                    self.pending_draw_offer = None

                    self.broadcast({
                        "type": "draw_result",
                        "success": False,
                        "message": "和局提議已取消，因為棋局已有新棋步。"
                    })

                # 廣播棋步結果
                self.broadcast({
                    "type": "move_result",
                    "success": True,
                    "message": result
                })

                # 廣播最新棋盤
                self.broadcast({
                    "type": "board_update",
                    "board": self.game.chess_board.board,
                    "current_player": self.game.current_player(),
                    "history": self.game.move_history
                })

                # 判斷遊戲是否結束
                if self.game.game_over:

                    if "和局" in result:

                        winner = "和局"
                        message_text = result

                    else:

                        winner = (
                            "白方" if player_color == "white" else "黑方"
                        )

                        message_text = f"將死！{winner}獲勝！"

                    print("\n==============================")
                    print("正在廣播遊戲結束訊息...")
                    print("目前連線人數：", len(self.clients))
                    print(f"遊戲結束：{message_text}")
                    print("==============================")

                    self.broadcast({
                        "type": "game_over",
                        "winner": winner,
                        "reason": (
                            "stalemate" if winner == "和局"
                            else "checkmate"
                        ),
                        "message": message_text
                    })

            # 重新開始
            elif message_type == "restart":

                if len(self.clients) == 2:

                    self.game.restart_game()
                    self.pending_draw_offer = None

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

    # 將玩家顏色轉成中文
    def color_name(self, color):

        if color == "white":
            return "白方"

        elif color == "black":
            return "黑方"

        return "未知玩家"

    # 啟動伺服器
    def start(self):

        self.server.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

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

                    player_color = (
                        "white" if player_number == 1 else "black"
                    )

                    self.player_colors[client] = player_color

                    player_name = (
                        "白方" if player_color == "white" else "黑方"
                    )

                    self.player_names[client] = player_name

                    print(
                        f"{player_name} 已加入遊戲，"
                        f"顏色：{player_color}"
                    )

                self.send_message(client, {
                    "type": "welcome",
                    "player": player_number,
                    "color": player_color,
                    "name": player_name
                })

                self.send_message(client, {
                    "type": "game_status",
                    "message": (
                        "等待另一位玩家連線。"
                        if player_number == 1
                        else "兩位玩家已連線，遊戲開始！"
                    )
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

            for client in list(self.clients):

                try:
                    client.close()
                except OSError:
                    pass

            print("伺服器已關閉。")


if __name__ == "__main__":

    chess_server = ChessServer()
    chess_server.start()
