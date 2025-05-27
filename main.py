import json
from modules.Simulator import *
import asyncio
import websockets
import json


sim = Simulator() # t for tyagunov

# ----- Handler registry -----
handlers = {}

def handler(action):
    def wrapper(func):
        handlers[action] = func
        return func
    return wrapper

@handler("run_once")
async def run_once(request):
    data = request['arguments']['data']

    try:
        res, img_path = await sim.run_iteration(data)
    except:
        pass
    
    return {
        "status": "done",
        "return": {
            "sim_error": res,
            "result_path": img_path
        }
    }

@handler("compute_parameters")
async def compute_parameters(request):
    data = request['arguments']['data']
    sel = request['arguments']['selected']



@handler("echo")
async def handle_echo(request):
    return {"return": request}


# ----- Request processor -----
async def process_message(websocket, line):
    try:
        req = json.loads(line)
    except json.JSONDecodeError:
        res =  {"error": "invalid_json"}

    action = req.get("execute")
    if action not in handlers:
        res = {"error": f"unknown_action '{action}'"}

    try:
        res = await handlers[action](req)
    except Exception as e:
        res = {"error": "handler_failed", "details": str(e)}
    
    await websocket.send(json.dumps(res) + "\n")


async def handler(websocket):
    async for message in websocket:
        try:
            print(message)
            asyncio.create_task(process_message(websocket, message))
        except json.JSONDecodeError:
            # if message is not JSON, just echo it
            await websocket.send("Error parsing json\n")

async def main():
    async with websockets.serve(handler, "0.0.0.0", 3001):
        print("WebSocket server started at ws://0.0.0.0:3001")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    asyncio.run(main())




# socat - UNIX-CONNECT:/tmp/pmt.sock
#     {"execute": "run_once", "arguments" : { "data": "Semestr2_data" }}
#     {"execute": "run_once", "arguments" : { "data": [, , , -0.001, 5, 0.612, 0.31, 0.299, 0.35, 0.5, 0.5, 0.5, 0.5, 5, 5, 5, 5, 0.001, 0.001, 0.001, 0.001, 0.153, 0.153, 0.153, 0.153, 0.078, 0.078, 0.078, 0.078, -0.3, 0.3, -0.3, 0.3, -0.79, -0.79, 0.79, 0.79, 0.35, 0.35, 0.35, 0.35, 0.04, 0.04, 0.04, 0.04, 0.29, 0.29, 0.29, 0.29, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.9, 0.1, 0.1, 0.1, 36, 0.015, 0.08, 1.1, 30, 0.08, 0.1, 30, 0, 100, 50, 5, 1, 9, 0.75, 0.1, 150] }}
#     {"execute": "run_once", "arguments" : { "data": {"m1":"114.11","Jnz":"34.283","x1":"-0.521","y1":"0","m2":"0","Jby":"0","Jbz":"0","h":"0","r":"0","m3(1)":"0","m3(2)":"0","m3(3)":"0","m3(4)":"0","m4(1)":"0","m4(2)":"0","m4(3)":"0","m4(4)":"0","Jmz1":"0","Jmz2":"0","Jmz3":"0","Jmz4":"0","Jon1":"0","Jon2":"0","Jon3":"0","Jon4":"0","Joz1":"0","Joz2":"0","Joz3":"0","Joz4":"0","a1":"0","a2":"0","a3":"0","a4":"0","b1":"0","b2":"0","b3":"0","b4":"0","p1":"0","p2":"0","p3":"0","p4":"0","c1":"0","c2":"0","c3":"0","c4":"0","d1":"0","d2":"0","d3":"0","d4":"0","x3(1)":"0","x3(2)":"0","x3(3)":"0","x3(4)":"0","z3(1)":"0","z3(2)":"0","z3(3)":"0","z3(4)":"0","z4(1)":"0","z4(2)":"0","z4(3)":"0","z4(4)":"0","Gв":"0","Gм":"0","Gо":"0","Gд":"0","Umax":"0","Tg":"0","n0":"0","Кп":"0","Кпс":"0","Cm":"0","Cl":"0","Ки":"0","Кис":"0","Ry":"0","Tf":"0","Кд":"0","Радиус":"0","Скорость":"0","Отклонение":"0","Время":"0","Тип траектории":"Прямая"} }}
#     {"execute": "echo", "arguments" : { "data": "Semestr2_data" }}