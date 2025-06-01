## запуск
```
docker build -t pmt .
docker run -it --rm -v %cd%\scrdumps:/scrdumps --name pmt -p 127.0.0.1:3000:3000 -p 127.0.0.1:5900:5900 -p 127.0.0.1:3001:3001 -p 127.0.0.1:80:80 pmt 
```

## server-side socket API
```
client -> server

request:
{"execute": str, "arguments" : obj }

response:
{"return": obj, "status": str }
```

#### commands:
create_task
запрашивает запуск программы с 
фиксированными параметрами ("selected": None)
или перебор ("selected": [str])
```
->
    {
        "execute": "create_task", 
        "arguments" : {
            "data": Semestr2_data,
            "selected": None | {str: [float]} # str - ключи data : float - значения для подстановки
        }
    }

<-
    {
        "return": {
            "task_id": str,
        },
        "status": "accepted" | "error"
    }
```

fetch_iteration
```
->
    {
        "execute": "fetch_iteration", 
        "arguments" : {
            "id": str,
        }
    }

<-
    {   
        "status": "in queue",
        "return": {
            "data": Semestr2_data,
            "selected": None | {str: [float]}
        }
    }

<-
    {   
        "status": "running",
        "return": {
            "data": Semestr2_data,
            "selected": None | {str: [float]},
            "vnc": int,
        }
    }

<-
    {   
        "status": "done",
        "return": {
            "data": Semestr2_data,
            "selected": None | {str: [float]},
            "result": {
                "sim_error": float,
                "path": str,
            }
        }
    }
```

## Simulator class
симулятор - многопоточный класс для управления симуляциями программ.
каждый запрос расчетов - добавление задачи Task в очередь
каждая задача Task состоит из одной или более итераций программы Iteration


#### objects:
```
Semestr2_data = {
    "m1": float,
    "Jnz": float,
    "x1": float,
    "y1": float,
    "m2": float,
    "Jby": float,
    "Jbz": float,
    "h": float,
    "r": float,
    "m3(1)": float,
    "m3(2)": float,
    "m3(3)": float,
    "m3(4)": float,
    "m4(1)": float,
    "m4(2)": float,
    "m4(4)": float,
    "Jmz1": float,
    "Jmz2": float,
    "Jmz3": float,
    "Jmz4": float,
    "Jon1": float,
    "Jon2": float,
    "Jon3": float,
    "Jon4": float,
    "Joz1": float,
    "Joz2": float,
    "Joz3": float,
    "Joz4": float,
    "a1": float,
    "a2": float,
    "a3": float,
    "a4": float,
    "b1": float,
    "b2": float,
    "b3": float,
    "b4": float,
    "p1": float,
    "p2": float,
    "p3": float,
    "p4": float,
    "c1": float,
    "c2": float,
    "c3": float,
    "c4": float,
    "d1": float,
    "d2": float,
    "d3": float,
    "d4": float,
    "x3(1)": float,
    "x3(2)": float,
    "x3(3)": float,
    "x3(4)": float,
    "z3(1)": float,
    "z3(2)": float,
    "z3(3)": float,
    "z3(4)": float,
    "z4(1)": float,
    "z4(2)": float,
    "z4(3)": float,
    "z4(4)": float,
    "Gв": float,
    "Gм": float,
    "Gо": float,
    "Gд": float,
    Umax: float,
    Tg: float,
    n0: float,
    "Кп": float,
    "Кпс": float,
    Cm: float,
    Cl: float,
    "Ки": float,
    "Кис": float,
    Ry: float,
    Tf: float,
    "Кд": float,
    "Радиус": float,
    "Скорость": float,
    "Отклонение": float,
    "Время": float,
    "Тип траектории": str # "Прямая" | "Окружность"
}

Iteration = {
    "id": str, # hex от входных данных
    "type": 1 | 2 | 3, # вариант проги (семестр)
    "data": Semestr2_data,
    "target": {str: [float] }, # переменные для перебора
    "_future": concurrent.futures.Future,
    "res_path": None | str,
    get_result()
}
```