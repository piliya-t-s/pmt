import json
from modules.macros.VM_sem2 import VM_sem2
from modules.eval_graph.eval_graph import *
import time
import asyncio
import threading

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

class Simulator:
    def __init__(self):
        self.count = 0
        pass    

    def parse_data(self, data):
        """data - объект Semestr2_data"""
        # print("labels:", labels)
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
        

    def _blocking_iteration(self, data):
        print(f"[{threading.get_ident()}] starting iteration")
        vals = self.parse_data(data)
        
        vm = VM_sem2(num=self.count)
        # self.count += 1

        time.sleep(0.2)
        vm.fill(vals)

        # сохраняемся
        vm.make_save("last_iteration")
        time.sleep(0.1)

        # запускаем
        vm.start_computing()

        # проверяем прошел ли экран загрузки
        vm.screendump("check")
        time.sleep(0.05)

        res_path = "scrdumps/" + vm._id + "check"
        counter = 0
        while not is_mostly_black(res_path):
            print(counter)
            if counter < 25:
                counter += 1    
            else:
                vm.stop()
                return (0, "timeout error")
                # raise Exception("симуляция занимает слишком много времени")
            
            # time.sleep(0.25)
            vm.move_mouse_rel(-500, -500)
            vm.screendump("check")
            time.sleep(0.25)
        
        time.sleep(0.25)
        vm.screendump("result")

        vm.stop()
        
        try:
            # считаем отклонение
            res = get_error_mask(res_path)
        except:
            print("result parse error")
            return (0, "result parse error")
        
        # сохраняем скриншот
        ppm_to_png(res_path, res_path + ".png")
        return res, res_path + ".png"
 
    async def run_iteration(self, data) -> tuple[int, str]:
        """проводит одну симуляцию по заданным параметрам,
        возвращает отклонение и путь к скриншоту"""

        return await asyncio.to_thread(self._blocking_iteration, data)

       