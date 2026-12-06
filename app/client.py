import socket
import random
from pathlib import Path
from typing import Literal
import json
from api.models import TransmissionMetric
from datetime import datetime

FOLDER = "bgs"
CLIENT_IP = ""
SERVER = ("localhost", 8000)
BOUND_DELI = f"BoundDelimeter{random.randint(1,1000)}"
TAIL = (f"--{BOUND_DELI}--\r\n").encode()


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


def get_header(
    method: Literal["GET", "POST", "PUT", "DELETE"],
    route: str,
    cont_len: int,
    cont_type: Literal["multipart/form-data", "application/json"],
    token: str,
) -> bytes:
    content_type = (
        f'{cont_type}; boundary="{BOUND_DELI}"'
        if cont_type == "multipart/form-data"
        else cont_type
    )
    header = (
        f"{method} /{route} HTTP/1.1\r\n"
        f"Host: {SERVER[0]}:{SERVER[1]}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {cont_len}\r\n"
        f"Authorization: Bearer {token}\r\n"
        f"\r\n"
    ).encode()
    return header


##############################################################
########### here starts the sending ##########################
##############################################################

# ==================================
# ========== files =================

# # POST
full_body = b""
for f in Path("bgs").glob("*"):
    folder_file = str(f).split("/")
    body = get_body(folder_file[1], get_file(f))
    full_body += body
    # # for one file
    break
content_length = len(full_body) + len(TAIL)
header = get_header(
    "POST",
    "files/",
    content_length,
    "multipart/form-data",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJuYXJ1dG91enVtYWtpIiwiZXhwIjoxNzk1MDkzOTMwfQ.7p4kgHK_fGCXkfzOxJ7aCTTMrN28fo7l6qo4mFU2ECM",
)
payload = header + full_body + TAIL

# # DELETE
# header = get_header('DELETE', "files/cat.jpg", 0, "application/json")
# payload = header


# §§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§§
# ==================================
# ========== send json data ========
# data = [
#     Metrics(filename="cat.jpg", size=595, send_time=datetime.now()),
#     Metrics(filename="dune.jpg", size=234, send_time=datetime.now()),
# ]

# full_body = [json.loads(d.model_dump_json()) for d in data]
# full_body = json.dumps(full_body).encode()
# content_length = len(full_body)
# header = get_header("POST", "metrics", content_length, cont_type="application/json")
# payload = header + full_body + b"\r\n"
# print(payload.decode())

# ==================================
# # ========== edit json data ========
# data = [
#     Metrics(filename="cat.jpg", size=595, send_time=datetime.now()),
#     Metrics(filename="dune.jpg", size=234, send_time=datetime.now()),
# ]

# full_body = [json.loads(d.model_dump_json()) for d in data]
# full_body = {
#     "filename": "cat.jpg",
#     "size": 3333,
#     "send_time": "2026-10-29T15:26:53.140Z",
#     "recv_time": "2026-10-29T15:26:53.140Z",
#     "rtt_time": 55,
#     "transmission_method": "5G",
# }
# full_body = json.dumps(full_body).encode()
# content_length = len(full_body)
# header = get_header(
#     "PUT", "metrics/28-Oct-2026.csv", content_length, cont_type="application/json"
# )
# payload = header + full_body + b"\r\n"
# print(payload.decode())


with socket.socket(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP) as sock:
    if CLIENT_IP:
        sock.bind((CLIENT_IP, 0))
    sock.connect(SERVER)
    sock.sendall(payload)
    while True:
        serv_resp = sock.recv(4096)
        if not serv_resp:
            break
        print(serv_resp.decode())
