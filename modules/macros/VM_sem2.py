from modules.macros.VM import VM
import time

class VM_sem2(VM):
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
        time.sleep(0.02)
        self.l_click()
        time.sleep(0.02)
        self.fill_table(values)
        time.sleep(0.02)
        self.send_key(['kp_enter'])
        time.sleep(0.02)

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

    def fill(self, values):
        all_none = all(x is None for x in values[:61])
        if not all_none:
            self.fill_param_platform(values[:61])
            time.sleep(0.02)
        all_none = all(x is None for x in values[61:77])
        if not all_none:
            self.fill_system_upr(values[61:77])
            time.sleep(0.02)
        all_none = all(x is None for x in values[77:])
        if not all_none:
            self.fill_trajectory(values[77:])
            time.sleep(0.02)