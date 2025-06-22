## запуск
```
docker build -t pmt .
docker run -it --rm -v %cd%\scrdumps:/scrdumps --name pmt -p 127.0.0.1:3000:3000 -p 127.0.0.1:5900:5900 -p 127.0.0.1:3001:3001 -p 127.0.0.1:80:80 pmt 
```

## server-side socket API
```
client -> server
client <- server

request:
{ "execute": str, "arguments" : obj }

response:
{ "status": str, "return": obj }

event:
{ "event": str, "return": obj }
```

#### commands:
submit_iteration
запрашивает запуск программы с 
фиксированными параметрами ("selected": None) //сейчас поддерживается только None
или перебор ("selected": [str])
```
->
    {
        "execute": "submit_iteration", 
        "arguments" : {
            "type": "1", "2", "3" // семестр
            "input": IterationInput,
            "selected": None | {str: [float]} //str - ключи data : float - значения для подстановки
        }
    }

<-
    {
        "return": {
            "id": str,
        },
        "status": "accepted" | "error"
    }
```

fetch_iteration
запрашивает результаты выполнения программы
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
            "id": str,
            "input": IterationInput,
            "output": None,
            "result": None
        }
    }

<-
    {   
        "status": "running",
        "return": {
            "id": str,
            "input": IterationInput,
            "output": str, //vnc address: "127.0.0.1:{port}"
            "result": None
        }
    }

<-
    {   
        "status": "done",
        "return": {
            "id": str,
            "input": IterationInput,
            "output": str, // result screenshot file name: on path /scrdumps/{filename}
            "result": {
                "sim_error": float
            }
        }
    }

<-
    {   
        "status": "error",
        "return": {
            "id": str,
            "input": IterationInput,
            "output": str, //error message 
            "result": "error"
        }
    }
```

### events
iteration_update
iteration status update
```
<-
    {   
        "event": "iteration_update",
        "return": fetch_iteration // corresponding fetch_iteration result
    } 
```

## Simulator class
Simulator - класс-поток для управления симуляциями программ.
каждый запрос расчетов - добавление задачи Iteration в очередь выполнения


#### classes:
```
sem2inp = {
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
    "Umax": float,
    "Tg": float,
    "n0": float,
    "Кп": float,
    "Кпс": float,
    "Cm": float,
    "Cl": float,
    "Ки": float,
    "Кис": float,
    "Ry": float,
    "T"f": float,
    "Кд": float,
    "Радиус": float,
    "Скорость": float,
    "Отклонение": float,
    "Время": float,
    "Тип траектории": str //"Прямая" | "Окружность"
}


not meant to be used! abstract class for input types
IterationInput():
    """not meant to be used! abstract class for input types"""

    __init__(self, inp:dict): // sem2inp
    
    as_list(self): list
    
    as_dict(self): dict


Semestr2Input(IterationInput):
    def _parse_dict_to_list(self, inp:dict) -> list:
        """парс данных конкретно по второму семестру
        data - dict по Semestr2Input"""

        res = []
        
        for l in labels:
            try:
                res.append(float(input[l]))
                
            except ValueError:
                if input[l] == "Прямая":
                    res.append(0)
                elif input[l] == "Окружность":
                    res.append(1)
                else:
                    res.append(0)

        return res

Iteration(self, input:IterationInput, target: None | dict, on_done=None)

    generate_id(inp:IterationInput) -> str:
        
    get_result(): self._future.result() | None
    
    get_status(self): "done" | "running" | "in queue"

    run(port): None //runs callback
       

```