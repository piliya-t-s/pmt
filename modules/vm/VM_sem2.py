from modules.vm.VM import VM
import time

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

class VM_sem2(VM):
    def parse_data(self, data):
        """data - объект Semestr2_data"""

        res = []
        
        for l in labels:
            try:
                res.append(float(data[l]))
                
            except ValueError:
                if data[l] == "Прямая":
                    res.append(0)
                elif data[l] == "Окружность":
                    res.append(1)
                else:
                    res.append(0)

        return res

    def hover_to_modelirovanie(self):
        self.move_mouse_rel(-1000, -1000)
        time.sleep(0.02)
        self.move_mouse_rel(50, 0)
        time.sleep(0.02)

    def hover_to_param_platform(self):
        self.hover_to_modelirovanie()
        time.sleep(0.01)
        self.l_click()
        time.sleep(0.01)
        self.move_mouse_rel(0, 15)
        time.sleep(0.05)

    def fill_param_platform(self, values):
        if len(values) != 61: 
            print("в параметрах платформы должно быть 61 значение, передано " + str(len(values)))
        
        self.hover_to_param_platform()
        time.sleep(0.02)
        self.l_click()
        time.sleep(0.02)
        self.fill_table(values)
        time.sleep(0.02)
        self.send_key(['kp_enter'])
        time.sleep(0.02)
        return

    def hover_to_system_upr(self):
        self.hover_to_modelirovanie()
        time.sleep(0.02)
        self.l_click()
        time.sleep(0.02) # без этого клик регается на открытие
        self.move_mouse_rel(0, 17)
        time.sleep(0.02)

    def fill_system_upr(self, values):
        if len(values) != 16: 
            print("в параметрах СУ должно быть 16 значений, передано " + str(len(values)))
        
        self.hover_to_system_upr()
        time.sleep(0.05)
        self.l_click()
        time.sleep(0.05)
        self.fill_table(values)
        time.sleep(0.05)
        self.send_key(['kp_enter'])
        time.sleep(0.05)

    def hover_to_trajectory(self):
        self.hover_to_modelirovanie()
        self.l_click()
        time.sleep(0.01) # без этого клик регается на открытие
        self.move_mouse_rel(0, 25)

    def fill_trajectory(self, values):
        if len(values) != 5: 
            print("в параметрах траектории должно быть 5 значений, передано " + str(len(values)))
        
        self.hover_to_trajectory()
        time.sleep(0.05)
        self.l_click()
        time.sleep(0.05)
        self.move_mouse_rel(15, 0)
        # выбор траектории
        if values[0] == 0: 
            self.move_mouse_rel(0, 32)
        else: 
            self.move_mouse_rel(0, 36)
        
        time.sleep(0.1)
        self.l_click()
        time.sleep(0.05)
        self.send_key(['tab'])
        time.sleep(0.01)
        self.fill_table(values[1:])
        print(values)
        time.sleep(0.1)
        self.send_key(['kp_enter'])
        time.sleep(0.02)
    
    def start_computing(self):
        time.sleep(0.025)
        self.hover_to_modelirovanie()
        time.sleep(0.025)
        self.l_click()
        time.sleep(0.025)
        self.move_mouse_rel(0, 35)
        time.sleep(0.025)
        self.l_click()
        time.sleep(0.025)
        self.send_key(['kp_enter'])
        time.sleep(0.025)

    def fill(self, data):

        values = self.parse_data(data)
        print(values)

        print("param_platform", values[:61])
        self.fill_param_platform(values[:61])
        time.sleep(0.02)

        print("system_upr", values[61:77])
        self.fill_system_upr(values[61:77])
        time.sleep(0.02)


        print("trajectory", values[77:])
        self.fill_trajectory(values[77:])
        time.sleep(0.02)