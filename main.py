import json
import logging
import tempfile
import asyncio
import traceback
import websockets
import io
import os
import uvicorn
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Request
from pydantic import BaseModel, create_model
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse, HTMLResponse
from modules.simulation.simulator import Simulator
from modules.vm.vm_manager import VMManager
from modules.simulation.semestr2_input import Semestr2Input
from modules.simulation.iteration import Iteration



mng = VMManager()
sim = Simulator(mng)

logger = logging.getLogger(__name__)

Semestr2InputModel = create_model("Semestr2InputModel", **Semestr2Input.TYPES)

app = FastAPI()

class ResultModel(BaseModel):
    status: str
    result: str | None = None

# ```
# ->
#     {
#         "execute": "submit_iteration",
#         "arguments" : {
#             "type": "1", "2", "3" // семестр
#             "input": IterationInput,
#             "selected": None | {str: [float]} //str - ключи data : float - значения для подстановки
#         }
#     }

# <-
#     {
#         "result": {
#             "id": str | None,
#             "error": None | str
#         },
#         "status": "accepted" | "error"
#     }
# ```

# If needed: detect HTTPS using the `X-Forwarded-Proto` header
# это вообще надо?
@app.middleware("http")
async def detect_https(request: Request, call_next):
    if request.headers.get("x-forwarded-proto") == "https":
        request.scope["scheme"] = "https"
    return await call_next(request)

class BaseResponse(BaseModel):
    status: str
    result: dict

class SubmitIterationRequest(BaseModel):
    type: str
    interactive: Optional[bool] = False
    selected: list[str] | None
    data: Semestr2InputModel

@app.post("/api/iterations/", response_model=BaseResponse)
async def submit_iteration(inp:SubmitIterationRequest): # type: ignore
    logger.info(str(inp.model_dump()))
    res = {
        "result": {
            "id": None,
            "error": None
        },
        "status": None
    }

    try:
        it = sim.submit_iteration(inp.model_dump())
        res['result']['id'] = it.id
        res["status"] = "done"
    except Exception as e:
        res["status"] = "error"
        res["result"]['error'] = str(e)
        return JSONResponse(status_code=500, content=res)

    logger.info(res)


    return JSONResponse(status_code=201, content=res)

@app.get("/api/iterations/{iter_id}")
async def fetch_iteration(iter_id:str):

    response = {
        "status": None,
        "result": {
            "id": None,
            "input": None,
            "output": None
        }
    }

    i = sim.fetch_iteration(iter_id)

    # means there were an error fetching
    if i is None:
        response["status"] = "error"
        response["result"]["output"] = "No iteration with such id"
        return response
    else:
        response["result"]["id"] = i.id
        response["result"]["input"] = i.input.dict

    logger.debug("Found iteration %s to fetch", i.id)
    status = i.get_status()
    logger.debug("Current status of iteration %s is %s", i.id, status)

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

@app.get("/api/iterations/{iter_id}/result")
def get_image(iter_id: str):
    try:
        i = sim.fetch_iteration(iter_id)
        res = i.get_result_screen()
    except Exception as e:
        return JSONResponse(status_code=500, content={"error":str(e)})
    # Convert to bytes buffer
    return StreamingResponse(
        io.BytesIO(res),
        media_type="image/png"
    )


# rename
@app.post("/api/export_input/")
async def export_input(inp:Semestr2InputModel):
    response = {
        "status": None,
        "result": {
            "data": None,
            "path": None
        }
    }

    # get result savefile bytes
    input = Semestr2Input(inp.model_dump())
    result_bytes = input.bytes
    _id = Iteration.generate_id(input)
    if result_bytes is None:
        response["status"] = "error"
        return response

    buffer = io.BytesIO(result_bytes)  # create in-memory bytes buffer
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/octet-stream",  # or specific mime type like "application/pdf"
        headers={"Content-Disposition": f"attachment; filename={_id}.TLD"},
    )

# rename
@app.post("/api/import_input/")
async def import_input(file: UploadFile = File(...)):
    response = {
        "status": None,
        "result": {
            "data": None
        }
    }

    content = await file.read()

    try:
        res = Semestr2Input(content).dict
    except Exception as e:
        return JSONResponse(status_code=422,
                            content={"status":"error",
                                     "result": str(e)})
    response["status"] = "done"
    response['result']['data'] = res
    return response
    # get result savefile bytes
    # result_bytes = sim.export_input(inp.dict(), None)

    # if result_bytes is None:
    #     response["status"] = "error"
    #     return response

    # buffer = io.BytesIO(result_bytes)  # create in-memory bytes buffer
    # buffer.seek(0)

    # return StreamingResponse(
    #     buffer,
    #     media_type="application/octet-stream",  # or specific mime type like "application/pdf"
    #     headers={"Content-Disposition": "attachment; filename=default.TLD"},
    # )

# STATIC_DIR_PATH = "/dist"
# Mount static under a helper path (not directly exposed)
# static_app = StaticFiles(directory=STATIC_DIR_PATH, html=True)
# app.mount("/__static", static_app)

# Middleware to serve static files for anything else except `/api`
# @app.middleware("http")
# async def custom_static_middleware(request: Request, call_next):
#     path = request.url.path

#     # If starts with /api, just forward to normal handlers
#     if path.startswith("/api"):
#         return await call_next(request)

#     # Otherwise, try to serve from static
#     static_path = os.path.join(STATIC_DIR_PATH, path.lstrip("/"))
#     if os.path.isfile(static_path):
#         return FileResponse(static_path)

#     # Fallback to index.html (for SPAs)
#     return FileResponse("dist/index.html")

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(threadName)s (%(thread)d) -  %(name)s - %(levelname)s - %(message)s"
    )

    uvicorn.run("main:app", host="0.0.0.0", port=80)
