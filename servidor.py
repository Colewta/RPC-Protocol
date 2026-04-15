import socket, threading, json

clientes = {}
historico = {}

def enviar(conn, obj):
    conn.send((json.dumps(obj) + "\n").encode())

def tratar_cliente(conn, addr):
    buffer = ""

    while True:
        try:
            data = conn.recv(4096).decode()
            if not data:
                break

            buffer += data

            while "\n" in buffer:
                linha, buffer = buffer.split("\n", 1)

                if not linha.strip():
                    continue

                req = json.loads(linha)

                op = req.get("operationId")
                args = req.get("args", {})
                rid = req.get("requestId")
                tipo = req.get("tipo", "RR")

                if op == "login":
                    user = args["user"]
                    clientes[user] = conn
                    result = f"{user} entrou"

                elif op == "broadcast":
                    msg = args["msg"]
                    for c in clientes.values():
                        enviar(c, {"type": "msg", "content": f"[BROADCAST] {msg}"})
                    result = "ok"

                elif op == "privado":
                    dest = args["dest"]
                    msg = args["msg"]
                    if dest in clientes:
                        enviar(clientes[dest], {"type": "msg", "content": f"[PRIVADO] {msg}"})
                        result = "ok"
                    else:
                        result = "usuario não encontrado"

                elif op == "listar":
                    result = list(clientes.keys())

                elif op == "ack":
                    if rid in historico:
                        del historico[rid]
                    continue

                else:
                    result = "erro"

                if tipo == "RRA":
                    historico[rid] = result

                if tipo in ["RR", "RRA"]:
                    enviar(conn, {
                        "messageType": "Reply",
                        "requestId": rid,
                        "result": result
                    })

        except:
            break

    conn.close()

def servidor():
    s = socket.socket()
    s.bind(("localhost", 5000))
    s.listen()

    while True:
        conn, addr = s.accept()
        threading.Thread(target=tratar_cliente, args=(conn, addr)).start()

servidor()