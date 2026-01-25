import socket
import json

class IPCClient:
    HOST = "127.0.0.1"
    PORT = 5555 

    @classmethod
    def send_update(cls, **kwargs):
        payload = {
            "type": "UPDATE",
            "payload": {
                "yaw": kwargs.get("yaw"),
                "pitch": kwargs.get("pitch"),
                "face_pose": kwargs.get("face_pose"),
            },
        }

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect((cls.HOST, cls.PORT))
            sock.sendall(json.dumps(payload).encode())
            sock.recv(1024)