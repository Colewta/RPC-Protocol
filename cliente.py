import socket, threading, json, uuid

def enviar(sock, op, args, tipo="RR"):
    rid = str(uuid.uuid4())

    msg = {
        "operationId": op,
        "args": args,
        "requestId": rid,
        "tipo": tipo
    }

    sock.send((json.dumps(msg) + "\n").encode())

def receber(sock):
    buffer = ""

    while True:
        try:
            data = sock.recv(4096).decode()
            if not data:
                continue

            buffer += data

            while "\n" in buffer:
                linha, buffer = buffer.split("\n", 1)

                if not linha.strip():
                    continue

                msg = json.loads(linha)

                if msg.get("type") == "msg":
                    print("\n" + msg["content"])

                elif msg.get("messageType") == "Reply":
                    print("\n[RESPOSTA]", msg["result"])

        except:
            break

def cliente():
    sock = socket.socket()
    sock.connect(("localhost", 5000))

    user = input("Nome: ")

    enviar(sock, "login", {"user": user}, "RR")

    threading.Thread(target=receber, args=(sock,), daemon=True).start()

    while True:
        msg = input()

        if msg.startswith("/p"):
            _, dest, texto = msg.split(" ", 2)
            enviar(sock, "privado", {"dest": dest, "msg": texto}, "RR")

        elif msg == "/listar":
            enviar(sock, "listar", {}, "RR")

        elif msg.startswith("/r "):
            enviar(sock, "broadcast", {"msg": msg[3:]}, "R")

        elif msg.startswith("/rr "):
            enviar(sock, "broadcast", {"msg": msg[4:]}, "RR")

        elif msg.startswith("/rra "):
            enviar(sock, "broadcast", {"msg": msg[5:]}, "RRA")

        else:
            enviar(sock, "broadcast", {"msg": msg}, "RR")

cliente()