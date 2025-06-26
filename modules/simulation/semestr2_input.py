import struct
import logging
import copy
from modules.simulation.iteration_input import IterationInput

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
    "m4(3)": float,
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
    "Cm": float,
    "Ry": float,
    "n0": float,
    "Cl": float,
    "Tf": float,
    "Кп": float,
    "Ки": float,
    "Кд": float,
    "Кпс": float,
    "Кис": float,

    "Тип траектории": int, # 0 - прямая,  1 - окружность
    "Радиус": float,
    "Скорость": float,
    "Отклонение": float,
    "Время": float
}

labels = list(sem2inp.keys())
t1_labels = labels[0:61]

t2_labels = labels[61:77]

t3_labels = labels[77:82]


logger = logging.getLogger(__name__)
class Semestr2Input(IterationInput):
    """2 semester implementation of IterationInput"""

    TYPES:dict = sem2inp
    LABELS:list = labels

    def __init__(self, inp:dict | list | bytes):
        logger.debug("Trying to parse input: %s", str(inp))
        # get input to dict then parse
        super().__init__(inp)

    @staticmethod
    def to_list(inp:dict) -> list:
        res = []

        for l in Semestr2Input.LABELS:
            try:
                res.append(float(inp[l]))
            except ValueError:
                print("input parse error")
                res.append(0)

        return res

    @staticmethod
    def to_bytes(inp:dict) -> bytes:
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

    @staticmethod
    def _from_bytes(inp:bytes) -> dict:
        inp = inp[:386]
        format_str = (f"<{len(t1_labels)}f" + f"{len(t2_labels)}f" +
                        "40x" + "h" + f"{len(t3_labels)-1}f" +
                        "2x" + "18x")

        val_list = list(struct.unpack(format_str, inp))
        val_list = [round(x, 3) for x in val_list]

        logger.debug("Parsed list from bytes: %s", str(val_list))
        res = Semestr2Input._from_list(val_list)

        return res

    @staticmethod
    def _from_list(inp:list) -> dict:

        res = {}

        for key, val in zip(labels, inp):
            res[key] = val

        return copy.deepcopy(res)
