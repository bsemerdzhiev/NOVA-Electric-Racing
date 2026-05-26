import socket
from queue import Queue

data_queue = Queue()

class MyTCPSocket:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listening = True
        self.client_conn = None

    def connect(self):
        self.sock.bind((self.host, self.port))
        self.sock.listen()
        print("listening...")


        client_conn, ip_address = self.sock.accept()
        print("connection accepted")
        self.client_conn = client_conn

    def send_data(self, data):
        self.client_conn.send(data.encode())

    def receive_data(self):
        while self.listening:
            buffer = ""
            while True:
                data = self.client_conn.recv(1024).decode("utf-8")
                if not data:
                    print("client disconnected")
                    self.listening = False
                    break

                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    # print("received:", line)
                    data_queue.put(line)

    def close(self):
        self.client_conn.close()
        self.sock.close()