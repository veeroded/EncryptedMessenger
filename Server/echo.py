import socket
from time import sleep, time
import threading
from random import randbytes

HOST = "127.0.0.1"  # The server's hostname or IP address
PORT = 65432  # The port used by the server

threads = []


def m():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        print(HOST)
        s.connect((HOST, PORT))
        s.sendall(randbytes(1024))
        sleep(10)

        data = s.recv(1024)
        print(f"Received {data!r}")


for i in range(10000):
    t = threading.Thread(
        target=m,
    )
    threads.append(t)

for t in threads:
    t.start()
for t in threads:
    t.join()
