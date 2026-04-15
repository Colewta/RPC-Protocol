import socket, json, uuid

class RemoteRef:
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port

def doOperation(ref, op, args):
    request_id = str(uuid.uuid4())

    msg = {
        "messageType": "Request",
        "requestId": request_id,
        "operationId": op,
        "args": args
    }

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((ref.ip, ref.port))
    sock.send(json.dumps(msg).encode())

    reply = json.loads(sock.recv(4096).decode())
    sock.close()

    return reply["result"]