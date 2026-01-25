import socket
import json
import threading

class IPCServer:
    HOST = "127.0.0.1"
    PORT = 5555

    state = {
        "yaw": 0.0,
        "pitch": 0.0,
        "face_pose": "unknown"
    }

    @classmethod
    def handle_client(cls, conn: socket.socket):
        data = conn.recv(4096)

        if not data:
            conn.close()
            return

        msg = json.loads(data.decode())

        with threading.Lock():
            if msg["type"] == "UPDATE":
                cls.state.update({
                    "yaw": msg["payload"]["yaw"] or cls.state["yaw"],
                    "pitch": msg["payload"]["pitch"] or cls.state["pitch"],
                    "face_pose": msg["payload"]["face_pose"] or cls.state["face_pose"],
                })
                conn.sendall(b"OK")

            elif msg["type"] == "GET":
                conn.sendall(json.dumps(cls.state).encode())
        
        conn.close()

    @classmethod
    def server_loop(cls):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind((cls.HOST, cls.PORT))
            sock.listen()

            print(f"[IPC] Listening on {cls.HOST}:{cls.PORT}")

            while True:
                conn, _ = sock.accept()
                threading.Thread(
                    target=cls.handle_client,
                    args=(conn,),
                    daemon=True,
                ).start()

if __name__ == '__main__':
    IPCServer.server_loop()