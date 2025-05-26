from modules.macros.VM import VM
import time
from modules.eval_graph.eval_graph import *

class VM_sem2(VM):
    def hover_to_modelirovanie(self):
        self.move_mouse_rel(-1000, -1000)
        time.sleep(0.05)
        self.move_mouse_rel(50, 0)
        time.sleep(0.05)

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
        time.sleep(0.05)
        self.l_click()
        time.sleep(0.05)
        self.fill_table(values)
        time.sleep(0.05)
        self.send_key(['kp_enter'])
        time.sleep(0.05)
        return

    def hover_to_system_upr(self):
        self.hover_to_modelirovanie()
        time.sleep(0.05)
        self.l_click()
        time.sleep(0.05) # без этого клик регается на открытие
        self.move_mouse_rel(0, 17)
        time.sleep(0.05)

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
        return

    def hover_to_trajectory(self):
        self.hover_to_modelirovanie()
        self.l_click()
        time.sleep(0.01) # без этого клик регается на открытие
        self.move_mouse_rel(0, 25)

    def fill_trajectory(self, values):
        if len(values) != 5: 
            print("в параметрах траектории должно быть 5 значений, передано " + str(len(values)))
        
        self.hover_to_trajectory()
        time.sleep(0.01)
        self.l_click()
        time.sleep(0.01)
        self.move_mouse_rel(15, 0)
        # выбор траектории
        if values[0] == 0: 
            self.move_mouse_rel(0, 32)
        else: 
            self.move_mouse_rel(0, 36)
        
        time.sleep(0.01)
        self.l_click()
        time.sleep(0.05)
        self.send_key(['tab'])
        time.sleep(0.01)
        self.fill_table(values[1:])
        print(values[:1])
        time.sleep(0.02)
        self.send_key(['kp_enter'])
    
    def start_computing(self):
        self.hover_to_modelirovanie()
        time.sleep(0.01)
        self.l_click()
        time.sleep(0.01)
        self.move_mouse_rel(0, 34)
        time.sleep(0.01)
        self.l_click()
        time.sleep(0.02)
        self.send_key(['kp_enter'])
        time.sleep(0.02)

    def fill(self, values):
        self.fill_param_platform(values[:61])
        time.sleep(0.05)
        self.fill_system_upr(values[61:77])
        time.sleep(0.05)
        self.fill_trajectory(values[77:])
        time.sleep(0.05)

    def run_iteration(self, vals) -> tuple[int, str]:
        # ставим значения
        self.fill(vals)

        # сохраняемся
        self.make_save("last_iteration")
        time.sleep(0.25)

        # запускаем
        self.start_computing()

        # проверяем прошел ли экран загрузки
        self.screendump("result")
        time.sleep(0.25)

        res_path = "scrdumps/" + self._id + "result"
        counter = 0
        while not is_mostly_black(res_path):
            if counter < 15:
                counter += 1
            else:
                raise Exception("симуляция занимает слишком много времени")
            
            time.sleep(0.25)
            self.move_mouse_rel(-500, -500)
            self.screendump("result")
            time.sleep(0.25)

        self.send_key(['kp_enter'])

        # считаем отклонение
        res = get_error_mask(res_path)
        
        return np.sum(res), res_path