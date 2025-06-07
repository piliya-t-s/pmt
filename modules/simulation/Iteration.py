# Iteration = {
#     "id": str, # hex от входных данных
#     "type": 1 | 2 | 3, # вариант проги (семестр)
#     "input": Semestr2_data,
#     "target": {str: [float] }, # переменные для перебора
#     "_future": concurrent.futures.Future,
#     "res_path": None | str,
#     get_result()
# }

from modules.vm.VM_sem2 import VM_sem2
from modules.eval_graph.eval_graph import *
from modules.vm.Iteration_input import Iteration_input
from modules.vm.Semestr2_input import Semestr2_input
import json
import hashlib
import threading
from modules.vm.VM import VM
import time

class Iteration:
    def __init__(self, input:Iteration_input, target: None | dict, on_done=None):
        if on_done is None:
            print("no callback specified")
        else:
            self._on_done = on_done

        # self._lock = threading.Lock()
        self.input = input
        # задаю айди по входным даным
        self.id = self._generate_id(input)
        self.target = target
        self.vnc_port = None
        self._future = None
        self.res_path = "scrdumps/" + self.id + "check"

    def _generate_id(self, inp:Iteration_input) -> str:
        json_str = json.dumps(inp.as_dict(), sort_keys=True)
        return hashlib.md5(json_str.encode()).hexdigest()[:4]
        
    def get_result(self):
        if self._future.done():
            return self._future.result()
        else:
            return None
    
    def get_status(self):
        if self._future.done():
            return "done"
        elif self._future.running():
            return "running"
        else:
            return "in queue"

    def run(self, port):
        if not isinstance(self.input, Semestr2_input):
            print("only sem2 supported now, given", type(self.input))
            return
        
        self.vnc_port = port
        
        # ==== config vm
        print(f"[{threading.get_ident()}] starting iteration")

        # json_str = json.dumps(self.input, sort_keys=True) 
        # vm_id = hashlib.md5(json_str.encode()).hexdigest()[:4]
        
        vm = VM_sem2(id=self.id)
        print(f"[{threading.get_ident()}] initialized VM {vm._id}")

        with self._sources_lock:
            disk = "/tmp/" + vm._id + "disk"
            prog = "/tmp/" + vm._id + "prog"
            vm.create_overlay("/drives/msdos_clean.qcow2", disk)
            vm.create_overlay("/drives/tyag.qcow2", prog)

        # ==== run vm
        vm.boot(disk, prog, vmstate="exec:cat /drives/sem2_vm", port=self.vnc_port)
        time.sleep(0.5)
        vm.fill(self.input)

        time.sleep(0.1)
        # сохраняемся
        vm.make_save("last_iteration")
        time.sleep(0.25)

        # ==== start
        vm.start_computing()
        print(f"[{threading.get_ident()}] with {vm._id} started computation")

        # проверяем прошел ли экран загрузки
        vm.screendump("check")
        time.sleep(0.05)

        
        print(f"[{threading.get_ident()}] with {vm._id} check in {self.res_path}")

        counter = 0
        timeout = 15
        while not is_mostly_black(self.res_path):
            print(f"[{threading.get_ident()}] with {vm._id} computation timeout: {counter}/{timeout} s")
            if counter < timeout:
                counter += 1
            else:
                vm.stop()
                return (0, "timeout error")
                # raise Exception("симуляция занимает слишком много времени")
            
            time.sleep(0.05)
            vm.move_mouse_rel(-500, -500)
            time.sleep(0.05)
            vm.screendump("check")
            time.sleep(1)
        
        time.sleep(0.25)
        vm.screendump("result")

        vm.stop()


        
        try:
            # считаем отклонение
            res = get_error_mask(self.res_path)
        except:
            print("result parse error")
            return (0, "result parse error")
        
        # сохраняем скриншот
        ppm_to_png(self.res_path, self.res_path + ".png")
        
        self.vnc_port = None
        self._on_done(self)
        return res, self.res_path + ".png"
