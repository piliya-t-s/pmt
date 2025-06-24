import struct
from modules.simulation.iteration_input import IterationInput

t1_labels = [
    "m1", "Jnz", "x1", "y1", "m2", "Jby", "Jbz",
    "h", "r", "m3(1)", "m3(2)", "m3(3)", "m3(4)", "m4(1)",
    "m4(2)", "m4(3)", "m4(4)", "Jmz1", "Jmz2", "Jmz3", "Jmz4",
    "Jon1", "Jon2", "Jon3", "Jon4", "Joz1", "Joz2", "Joz3",
    "Joz4", "a1", "a2", "a3", "a4", "b1", "b2",
    "b3", "b4", "p1", "p2", "p3", "p4", "c1",
    "c2", "c3", "c4", "d1", "d2", "d3", "d4",
    "x3(1)", "x3(2)", "x3(3)", "x3(4)", "z3(1)", "z3(2)", "z3(3)",
    "z3(4)", "z4(1)", "z4(2)", "z4(3)", "z4(4)"
]

t2_labels = [
    "Gв", "Gм", "Gо", "Gд", "Umax",
    "Tg", "Cm", "Ry", 
    "n0", "Cl", "Tf",
    "Кп", "Ки", "Кд", 
    "Кпс", "Кис", 
]

t3_labels = [
    "Тип траектории",
    "Радиус", "Скорость",
    "Отклонение", "Время"
]

labels = t1_labels + t2_labels + t3_labels


class Semestr2Input(IterationInput):
    """2 semester implementation of IterationInput"""
    def __init__(self, inp:dict):
        

        # надо привести значения к стандартному виду
        if inp["Тип траектории"] == "Прямая":
            inp["Тип траектории"] = 0
        else:
            inp["Тип траектории"] = 1
        super().__init__(inp)

    def _parse_dict_to_list(self, inp:dict) -> list:
        """парс данных конкретно по второму семестру
        data - dict по Semestr2Input"""

        res = []

        for l in labels:
            try:
                res.append(float(inp[l]))
            except ValueError:
                print("input parse error")
                res.append(0)

        return res

    def _parse_dict_to_bytes(self, inp:dict) -> bytes:
        res = bytearray()

        # tables 1,2
        for l12 in t1_labels + t2_labels:
            res += struct.pack('<f', float(inp[l12]))

        # место под таблицу синтеза, ее нет
        res += bytes(40)

        # table 3
        for l3 in t3_labels:
            if l3 == "Тип траектории":
                res += struct.pack('<h', int(inp[l3]))
                continue
            res += struct.pack('<f', float(inp[l3]))

        # выбор координат
        res += struct.pack('<h', 1)

        # конец файла, я точно не знаю что это
        postfix = [b'\x00', b'\x00', b'\x00', b'\x00',
                   b'\x80', b'\x3F', b'\xCD', b'\xCC',
                   b'\xCC', b'\x3D', b'\x00', b'\x00',
                   b'\x20', b'\x41', b'\x00', b'\x00',
                   b'\x0A', b'\x00']
        for i in postfix:
            res += i

        return res
