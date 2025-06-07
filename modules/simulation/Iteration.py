from modules.vm.Sem2VM import Sem2VM
from modules.eval_graph.eval_graph import *
from modules.vm.IterationInput import IterationInput
from modules.vm.Semestr2Input import Semestr2Input
import json
import hashlib
import threading
import time
import concurrent.futures

class Iteration:
    def __init__(self, input:IterationInput, target: None | dict):
        self.input = input
        # задаю айди по входным даным
        self.id = self._generate_id(input)
        self.target = target
        self._future: concurrent.futures.Future = None
        self.vnc_port: str = None
        self._future = None
        self.res_path = "scrdumps/" + self.id + "check"

    @staticmethod
    def _generate_id(inp:IterationInput) -> str:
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

    def run(self, port, on_done):
        if on_done is None:
            print("no callback specified")

        if not isinstance(self.input, Semestr2Input):
            print("only sem2 supported now, given", type(self.input))
            return
        
        self.vnc_port = port
        
        # ==== config vm
        print(f"[{threading.get_ident()}] starting iteration")

        # json_str = json.dumps(self.input, sort_keys=True) 
        # vm_id = hashlib.md5(json_str.encode()).hexdigest()[:4]
        
        vm = Sem2VM(id=self.id)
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
        on_done(self)
        return res, self.res_path + ".png"
