from modules.macros.VM import VM
import time

class VM_sem2(VM):
    def hover_to_modelirovanie(self):
        self.move_mouse_rel(-1000, -1000)
        time.sleep(0.05)
        self.move_mouse_rel(50, 0)

    def hover_to_param_platform(self):
        self.hover_to_modelirovanie()
        self.l_click()
        self.move_mouse_rel(0, 15)

    def fill_param_platform(self, values):
        if len(values) != 61: 
            print("в параметрах платформы должно быть 61 значение, передано " + str(len(values)))
        
        self.hover_to_param_platform()
        self.l_click()
        time.sleep(0.01)
        self.fill_table(values)
        time.sleep(0.01)
        self.send_key(['kp_enter'])


    def hover_to_system_upr(self):
        self.hover_to_modelirovanie()
        self.l_click()
        time.sleep(0.01) # без этого клик регается на открытие
        self.move_mouse_rel(0, 17)

    def fill_system_upr(self, values):
        if len(values) != 16: 
            print("в параметрах СУ должно быть 16 значений, передано " + str(len(values)))
        
        self.hover_to_system_upr()
        self.l_click()
        time.sleep(0.01)
        self.fill_table(values)
        time.sleep(0.01)
        self.send_key(['kp_enter'])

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
        time.sleep(0.01)
        self.send_key(['tab'])
        time.sleep(0.01)
        self.fill_table(values[1:])
        time.sleep(0.01)
        self.send_key(['kp_enter'])
    
    def run(self, values):
        self.fill_param_platform(values[:61])
        time.sleep(0.01)
        self.fill_system_upr(values[61:77])
        time.sleep(0.01)
        self.fill_trajectory(values[77:])
