import socket
import json

class IPCReader:
    HOST = "127.0.0.1"
    PORT = 5555

    @classmethod
    def get_state(cls):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.connect((cls.HOST, cls.PORT))
            sock.sendall(json.dumps({"type": "GET"}).encode())
            data = sock.recv(4096)
            
            return json.loads(data.decode())