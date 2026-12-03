import socket
import threading

HOST = "127.0.0.1"
PORT = 65432

threads = [threading.Thread]


def HandleRequest(conn, addr):
    with conn:
        print(f"Connected by {addr}")
        while True:
            data = conn.recv(1024)
            if not data:
                break
            conn.sendall(data)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    while True:
        s.listen()
        conn, addr = s.accept()
        threads.append(threading.Thread(target=HandleRequest, args=(conn, addr)))
        threads[-1].start()
