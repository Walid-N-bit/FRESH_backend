import socket
import random
from pathlib import Path

FOLDER = "bgs"
CLIENT_IP = ""
SERVER = ("localhost", 8000)
BOUND_DELI = f"BoundDelimeter{random.randint(1,1000)}"
TAIL = (f"--{BOUND_DELI}--\r\n").encode()

ROUTE = "upload_many"


def get_file(path: str):
    with open(path, "rb") as f:
        file = f.read()
    return file


def get_body(filename: str, file_data: bytes):
    return (
        (
            f"--{BOUND_DELI}\r\n"
            f'Content-Disposition: form-data; name="files"; filename="{filename}"\r\n'
            f"Content-Type: image/jpeg\r\n"
            f"\r\n"
        ).encode()
        + file_data
        + b"\r\n"
    )


##############################################################
########### here starts the sending ##########################
##############################################################

full_body = b""

for f in Path("bgs").glob("*"):
    folder_file = str(f).split("/")
    body = get_body(folder_file[1], get_file(f))
    full_body += body

content_length = len(full_body) + len(TAIL)

header = (
    f"POST /{ROUTE} HTTP/1.1\r\n"
    f"Host: localhost:8000\r\n"
    f'Content-Type: multipart/form-data; boundary="{BOUND_DELI}"\r\n'
    f"Content-Length: {content_length}\r\n"
    f"\r\n"
).encode()

payload = header + full_body + TAIL

with socket.socket(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP) as sock:
    # sock.bind((CLIENT_IP, 0))
    sock.connect(SERVER)
    sock.sendall(payload)
    while True:
        serv_resp = sock.recv(4096)
        if not serv_resp:
            break
        print(serv_resp.decode())
