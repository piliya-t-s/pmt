import json
from modules.simulation.Simulator import *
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

@handler("create_task")
def create_task(arguments):
    try:
        iter = sim.create_task(arguments)
        return  {
            "return": {
                "task_id": iter.id,
            },
            "status": "accepted"
        }
    except Exception as e:
        return  {
            "return": {
                "details": str(e)
            },
            "status": "error"
        }
        
@handler("fetch_iteration")
def fetch_iteration(arguments):
    i = sim.fetch_iteration(arguments['id'])
    status = i.get_status()
    if status == "in queue":
        return     {   
            "status": "in queue",
            "return": {
                "data": i.data,
                "selected": i.target
            }
        }
    
    elif status == "running":
        return {   
            "status": "running",
            "return": {
                "data": i.data,
                "selected": i.target,
                "vnc": i._vm._vnc_port,
            }
        }
    
    elif status == "done":
        return  {   
            "status": "done",
            "return": {
                "data": i.data,
                "selected": i.target,
                "result": {
                    "sim_error": i._future.result(),
                    "path": i.res_path,
                }
            }
        }

@handler("echo")
def handle_echo(arguments):
    return {"return": arguments}


# ----- Request processor -----
async def process_message(websocket, line):
    try:
        req = json.loads(line)
    except json.JSONDecodeError:
        res =  {"error": "invalid_json"}
        await websocket.send(json.dumps(res) + "\n")
        return

    action = req.get("execute")

    if action not in handlers:
        res = {"error": f"unknown_action '{action}'"}

    try:
        res = handlers[action](req['arguments'])
    except Exception as e:
        res = {"error": "handler_failed", "details": str(e)}
    
    await websocket.send(json.dumps(res) + "\n")


async def handler(websocket):
    async for message in websocket:
        try:
            print(message)
            await asyncio.create_task(process_message(websocket, message))
        except json.JSONDecodeError:
            # if message is not JSON, just echo it
            await websocket.send("Error parsing json\n")

async def main():
    async with websockets.serve(handler, "0.0.0.0", 3001):
        print("WebSocket server started at ws://0.0.0.0:3001")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    sim.start()
    asyncio.run(main())




# socat - UNIX-CONNECT:/tmp/pmt.sock
#     {"execute": "run_once", "arguments" : { "data": "Semestr2_data" }}
#     {"execute": "run_once", "arguments" : { "data": [, , , -0.001, 5, 0.612, 0.31, 0.299, 0.35, 0.5, 0.5, 0.5, 0.5, 5, 5, 5, 5, 0.001, 0.001, 0.001, 0.001, 0.153, 0.153, 0.153, 0.153, 0.078, 0.078, 0.078, 0.078, -0.3, 0.3, -0.3, 0.3, -0.79, -0.79, 0.79, 0.79, 0.35, 0.35, 0.35, 0.35, 0.04, 0.04, 0.04, 0.04, 0.29, 0.29, 0.29, 0.29, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.9, 0.1, 0.1, 0.1, 36, 0.015, 0.08, 1.1, 30, 0.08, 0.1, 30, 0, 100, 50, 5, 1, 9, 0.75, 0.1, 150] }}
# a =  '{"data": {"m1": "108.91", "Jnz": "34.281","x1": "0.022","y1": "0.001","m2": "5.578","Jby": "0.795","Jbz": "0.357","h": "0.525","r": "0.350","m3(1)": "0.500","m3(2)": "0.5","m3(3)": "0.5","m3(4)": "0.5",    "m4(1)": "2.562",    "m4(2)": "2.562",    "m4(3)": "2.562",    "m4(4)": "2.562",    "Jmz1": "0.001",    "Jmz2": "0.001",    "Jmz3": "0.001",    "Jmz4": "0.001",    "Jon1": "0.314",    "Jon2": "0.314",    "Jon3": "0.314",    "Jon4": "0.314",    "Joz1": "0.157",    "Joz2": "0.157",    "Joz3": "0.157",    "Joz4": "0.157",    "a1": "-0.032",    "a2": "0.033",    "a3": "-0.033",    "a4": "0.032",    "b1": "0.815",    "b2": "0.815",    "b3": "-0.835",    "b4": "-0.835",    "p1": "0.1",    "p2": "0.1",    "p3": "0.1",    "p4": "0.1",    "c1": "0.04",    "c2": "0.04",    "c3": "0.04",    "c4": "0.04",    "d1": "0.03",    "d2": "0.03",    "d3": "0.03",    "d4": "0.03",    "x3(1)": "0",    "x3(2)": "0",    "x3(3)": "0",    "x3(4)": "0",    "z3(1)": "0",    "z3(2)": "0",    "z3(3)": "0",    "z3(4)": "0",    "z4(1)": "0",    "z4(2)": "0",    "z4(3)": "0",    "z4(4)": "0",    "Gв": "0.9",    "Gм": "0.1",    "Gо": "0.1",    "Gд": "0.1",    "Umax": "36",    "Tg": "0.05",    "n0": "100",    "Кп": "10",    "Кпс": "50",    "Cm": "0.150",    "Cl": "0.08",    "Ки": "0",    "Кис": "5",    "Ry": "1.1",    "Tf": "0.15",    "Кд": "30",    "Радиус": "9",    "Скорость": "0.75",    "Отклонение": "0.1",    "Время": "150",    "Тип траектории": "Окружность"  },  "selected": ["b1"]}'

# args = json.loads(a)
#     {"execute": "echo", "arguments" : { "data": "Semestr2_data" }}