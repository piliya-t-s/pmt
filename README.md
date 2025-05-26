## запуск
```
docker build -t pmt .
docker run --rm -v %cd%\scrdumps:/scrdumps --name genetyaga -p 3000:3000 -p 5900:5900 pmt 
```

## server-side socket API
в текущей версии апи синхронное и не предназначено для использования несколькими клиентами
```
client -> server

request:
{"execute": str, "arguments" : obj }

response:
{"return": obj }

event:
{"event" : str, "data": obj }
```

#### commands:
run_once
запускает программу с фиксированными параметрами
```
->
    {"execute": "run_once", 
    "arguments" : {
        "data": Semestr2_data
    }}

<-
    {"return": {
        "sim_error": float,
        "result_path": str
    }}
```
compute_parameters
перебирает параметр selected, фиксируя остальные, возвращает его значение с наименьшей ошибкой
```
->
    {"execute": "compute_parameter", 
    "arguments" : {
        "data": Semestr2_data,
        "selected": [str]
    }}

<-
    {"return": {
        "sim_error": float,
        "result_path": str,
        "result": obj
    }}
```

#### objects:
Semestr2_data
самый важный объект
```
{
  "data": {
    "n1": float,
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
  },
  selected: [str] # из параметров выше
}

```