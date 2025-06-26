import json
import logging
import asyncio
import traceback
import websockets

from modules.simulation.simulator import Simulator
from modules.vm.vm_manager import VMManager
from modules.simulation.semestr2_input import Semestr2Input

logger = logging.getLogger(__name__)

def format_exception(e: Exception):
    """adds traceback to error message"""

    tb = traceback.extract_tb(e.__traceback__)
    res = []
    for trace in tb:
        res.append("error message: " + str(e) + " file " + trace.filename + " line " + str(trace.lineno))
    return str(res)

mng = VMManager()
sim = Simulator(mng) # t for tyagunov

# ----- Handler registry -----
handlers = {}

def handler(action):
    def wrapper(func):
        handlers[action] = func
        return func
    return wrapper

# {
#     "execute": "submit_iteration",
#     "arguments" : {
#         "type": "1", "2", "3" // семестр
#         "input": IterationInput,
#         "selected": None | {str: [float]} //str - ключи data : float - значения для подстановки
#     }
# }s
@handler("submit_iteration")
def submit_iteration(arguments:dict):
    try:
        iteration = sim.submit_iteration(arguments)
        return  {
            "result": {
                "id": iteration.id,
                "error": None
            },
            "status": "accepted"
        }
    except Exception as e: # pylint: disable=broad-exception-caught
        return  {
            "result": {
                "id": None,
                "error": format_exception(e)
            },
            "status": "error"
        }

# {
#     "execute": "fetch_iteration",
#     "arguments" : {
#         "id": str,
#     }
# }
@handler("fetch_iteration")
def fetch_iteration(arguments:dict):

    response = {
        "status": None,
        "result": {
            "id": None,
            "input": None,
            "output": None
        }
    }

    req_id = arguments['id']
    i = sim.fetch_iteration(req_id)

    # means there were an error fetching
    if i is None:
        response["status"] = "error"
        response["result"]["output"] = "No iteration with such id"
        return response
    else:
        response["result"]["id"] = i.id
        response["result"]["input"] = i.input.dict

    status = i.get_status()
    response["status"] = status

    if status == "done":
        response["result"]["output"] = i.get_result()
        return response

    if status == "running":
        response["result"]["output"] = i.vnc_port
        return response

    if status == "in queue":
        return response

    if status == "error":
        # means there was an error while running iteration
        response["status"] = "error"
        response["result"]["output"] = i.get_result()
        return response
    else:
        # falling here means some very strange conditions and error
        response["status"] = "error"
        response["result"]["output"] = "Unknown error while fetching"

    return response


# {
#     "execute": "export_input",
#     "arguments" : {
#         "data": IterationInput,
#         "path": str
#     }
# }
@handler("export_input")
def export_input(arguments:dict):
    response = {
        "status": None,
        "result": {
            "data": None,
            "path": None
        }
    }

    res_path = sim.export_input(arguments['data'], arguments['path'])

    if res_path is None:
        response["status"] = "error"
        return response

    response["status"] = "done"
    response["result"]["data"] = arguments["data"]
    response["result"]["path"] = res_path
    return response


# {
#     "execute": "export_result",
#     "arguments" : {
#         "id": str,
#         "path": str
#     }
# }
@handler("export_result")
def export_result(arguments:dict):
    response = {
        "status": None,
        "result": {
            "id": None,
            "path": None
        }
    }

    iteration = sim.fetch_iteration(arguments['id'])

    if iteration is None:
        response["status"] = "error"
        return response
    else:
        response["result"]["id"] = iteration.id

    res_path = iteration.save_result_screen(arguments['path'])

    if res_path is None:
        response["status"] = "error"
        return response

    response["status"] = "done"
    response["result"]["path"] = res_path
    return response

@handler("echo")
def handle_echo(arguments:dict):
    return {"result": arguments}


# ----- Request processor -----
async def socket_ware(websocket):
    async for message in websocket:

        try:
            req = json.loads(message)
            action = req.get("execute")
        except json.JSONDecodeError:
            res = {"error": "invalid_json"}

        try:
            res = handlers[action](req['arguments'])
            res["command"] = action
        except KeyError:
            res = {"error": f"unknown_action '{action}'"}
        except Exception as e: # pylint: disable=broad-exception-caught
            res = {"error": "handler_failed", "details": format_exception(e)}

        await websocket.send(json.dumps(res) + "\n")

async def main():
    port = 3001
    async with websockets.serve(socket_ware, "0.0.0.0", port):
        logger.info("WebSocket server started at ws://0.0.0.0:%i", port)
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    sim.start()
    asyncio.run(main())




# socat - UNIX-CONNECT:/tmp/pmt.sock
#     {"execute": "run_once", "arguments" : { "data": "Semestr2_data" }}
#     {"execute": "run_once", "arguments" : { "data": [, , , -0.001, 5, 0.612, 0.31, 0.299, 0.35, 0.5, 0.5, 0.5, 0.5, 5, 5, 5, 5, 0.001, 0.001, 0.001, 0.001, 0.153, 0.153, 0.153, 0.153, 0.078, 0.078, 0.078, 0.078, -0.3, 0.3, -0.3, 0.3, -0.79, -0.79, 0.79, 0.79, 0.35, 0.35, 0.35, 0.35, 0.04, 0.04, 0.04, 0.04, 0.29, 0.29, 0.29, 0.29, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.9, 0.1, 0.1, 0.1, 36, 0.015, 0.08, 1.1, 30, 0.08, 0.1, 30, 0, 100, 50, 5, 1, 9, 0.75, 0.1, 150] }}
# a =  '{"data": {"m1": "108.91", "Jnz": "34.281","x1": "0.022","y1": "0.001","m2": "5.578","Jby": "0.795","Jbz": "0.357","h": "0.525","r": "0.350","m3(1)": "0.500","m3(2)": "0.5","m3(3)": "0.5","m3(4)": "0.5",    "m4(1)": "2.562",    "m4(2)": "2.562",    "m4(3)": "2.562",    "m4(4)": "2.562",    "Jmz1": "0.001",    "Jmz2": "0.001",    "Jmz3": "0.001",    "Jmz4": "0.001",    "Jon1": "0.314",    "Jon2": "0.314",    "Jon3": "0.314",    "Jon4": "0.314",    "Joz1": "0.157",    "Joz2": "0.157",    "Joz3": "0.157",    "Joz4": "0.157",    "a1": "-0.032",    "a2": "0.033",    "a3": "-0.033",    "a4": "0.032",    "b1": "0.815",    "b2": "0.815",    "b3": "-0.835",    "b4": "-0.835",    "p1": "0.1",    "p2": "0.1",    "p3": "0.1",    "p4": "0.1",    "c1": "0.04",    "c2": "0.04",    "c3": "0.04",    "c4": "0.04",    "d1": "0.03",    "d2": "0.03",    "d3": "0.03",    "d4": "0.03",    "x3(1)": "0",    "x3(2)": "0",    "x3(3)": "0",    "x3(4)": "0",    "z3(1)": "0",    "z3(2)": "0",    "z3(3)": "0",    "z3(4)": "0",    "z4(1)": "0",    "z4(2)": "0",    "z4(3)": "0",    "z4(4)": "0",    "Gв": "0.9",    "Gм": "0.1",    "Gо": "0.1",    "Gд": "0.1",    "Umax": "36",    "Tg": "0.05",    "n0": "100",    "Кп": "10",    "Кпс": "50",    "Cm": "0.150",    "Cl": "0.08",    "Ки": "0",    "Кис": "5",    "Ry": "1.1",    "Tf": "0.15",    "Кд": "30",    "Радиус": "9",    "Скорость": "0.75",    "Отклонение": "0.1",    "Время": "150",    "Тип траектории": "Окружность"  },  "selected": ["b1"]}'

# args = json.loads(a)
#     {"execute": "echo", "arguments" : { "data": "Semestr2_data" }}