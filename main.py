import socket
import json
import os

from modules.macros.VM_sem2 import VM_sem2

SOCKET_PATH = "/tmp/pmt.sock"

# ----- Handler registry -----
handlers = {}

def handler(action):
    def wrapper(func):
        handlers[action] = func
        return func
    return wrapper

@handler("run_once")
def handle_ping(request):
    data = request['arguments']['data']
    print
    vm = VM_sem2()

    res = [0, 0]
    try:
        res = vm.run_iteration(data)
    except Exception as e:
        print(e)

    vm.stop()

    return     {"return": {
        "sim_error": res[0],
        "result_path": res[1]
    }}

@handler("echo")
def handle_echo(request):
    return {"return": request}


# ----- Request processor -----
def process_request(line):
    try:
        req = json.loads(line)
    except json.JSONDecodeError:
        return {"error": "invalid_json"}

    action = req.get("execute")
    if action not in handlers:
        return {"error": f"unknown_action '{action}'"}

    try:
        return handlers[action](req)
    except Exception as e:
        return {"error": "handler_failed", "details": str(e)}


# ----- Server loop -----
if os.path.exists(SOCKET_PATH):
    os.unlink(SOCKET_PATH)

server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
server.bind(SOCKET_PATH)
server.listen()

print("Server listening...")

while True:
    conn, _ = server.accept()
    with conn, conn.makefile("r") as f_in, conn.makefile("w") as f_out:
        for line in f_in:
            response = process_request(line.strip())
            f_out.write(json.dumps(response) + "\n")
            f_out.flush()



# socat - UNIX-CONNECT:/tmp/pmt.sock
#     {"execute": "run_once", "arguments" : { "data": "Semestr2_data" }}
#     {"execute": "run_once", "arguments" : { "data": [114.11, 34.283, -0.521, -0.001, 5, 0.612, 0.31, 0.299, 0.35, 0.5, 0.5, 0.5, 0.5, 5, 5, 5, 5, 0.001, 0.001, 0.001, 0.001, 0.153, 0.153, 0.153, 0.153, 0.078, 0.078, 0.078, 0.078, -0.3, 0.3, -0.3, 0.3, -0.79, -0.79, 0.79, 0.79, 0.35, 0.35, 0.35, 0.35, 0.04, 0.04, 0.04, 0.04, 0.29, 0.29, 0.29, 0.29, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.9, 0.1, 0.1, 0.1, 36, 0.015, 0.08, 1.1, 30, 0.08, 0.1, 30, 0, 100, 50, 5, 1, 9, 0.75, 0.1, 150] }}
#     {"execute": "echo", "arguments" : { "data": "Semestr2_data" }}