from modules.vm.iteration_input import IterationInput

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
    """2 semester implemenntation of IterationInput"""

    def _parse_data(self, inp:dict) -> list:
        """парс данных конкретно по второму семестру
        data - dict по Semestr2Input"""

        res = []

        for l in labels:
            try:
                res.append(float(inp[l]))

            except ValueError:
                if inp[l] == "Прямая":
                    res.append(0)
                elif inp[l] == "Окружность":
                    res.append(1)
                else:
                    res.append(0)

        return res
