from modules.vm.VM_sem2 import VM_sem2
from modules.eval_graph.eval_graph import *
from modules.simulation.Iteration import Iteration

import hashlib
import time
import threading
import concurrent.futures
import json

ports = [i for i in range(5900, 6001)]

    
class Simulator(threading.Thread):
# =========== control
    def __init__(self):
        super().__init__()

        # лок на файлы дисков для запуска 2 сема
        self._sem2_sources_lock = threading.Lock()
        self._ports = threading.Queue()

        self._iterations_lock = threading.Lock()
        self._iterations = {}

        self._stop = threading.Event()
        self._stop.clear()

        self._iter_executor = concurrent.futures.ThreadPoolExecutor(max_workers=10)

    def stop(self):
        self._iter_executor.shutdown(cancel_futures=True)
        self._stop.set()

# ============ event loop
    def run(self):
        while not self._stop.is_set():
            pass

    def _handle_task(self, iter: Iteration):
        if iter.type == 2:
            future = self._iter_executor.submit(self._sem2_iteration, iter)
        else:
            future = None
        
        iter._future = future

# ============ interaction
    def create_task(self, arguments: dict) -> Iteration:
        """puts a job into simulator queue"""
        
        iter = Iteration(arguments['data'], arguments['selected'])
        
        with self._iterations_lock:
            # return same if exists
            try:
                return self._iterations[iter.id]
            except KeyError:
                self._iterations[iter.id] = iter

        print("Receieved iter ", iter.id, arguments['data'], arguments['selected'])
        self._handle_task(iter)

        return iter
    
    def fetch_iteration(self, id:str) -> Iteration:
        """retrives an interation from tracker"""

        try:
            return self._iterations[id]
        except KeyError:
            return None
        
    
    def _sem2_iteration(self, iter):

        # ==== config vm
        print(f"[{threading.get_ident()}] starting iteration")

        json_str = json.dumps(iter.data, sort_keys=True) 
        vm_id = hashlib.md5(json_str.encode()).hexdigest()[:4]

        vm = VM_sem2(id=vm_id)
        print(f"[{threading.get_ident()}] initialized VM {vm._id}")

        with self._sem2_sources_lock:
            disk = "/tmp/" + vm._id + "disk"
            prog = "/tmp/" + vm._id + "prog"
            vm.create_overlay("/drives/msdos_clean.qcow2", disk)
            vm.create_overlay("/drives/tyag.qcow2", prog)
        
        iter._vm = vm

        # ==== run vm
        vm.boot(disk, prog, vmstate="exec:cat /drives/sem2_vm")
        time.sleep(0.5)
        vm.fill(iter.data)

        # сохраняемся
        vm.make_save("last_iteration")
        time.sleep(0.1)

        # ==== start
        vm.start_computing()
        print(f"[{threading.get_ident()}] with {vm._id} started computation")

        # проверяем прошел ли экран загрузки
        vm.screendump("check")
        time.sleep(0.05)

        
        print(f"[{threading.get_ident()}] with {vm._id} check in {iter.res_path}")

        counter = 0
        timeout = 15
        while not is_mostly_black(iter.res_path):
            print(f"[{threading.get_ident()}] with {vm._id} computation timeout: {counter}/{timeout} s")
            if counter < timeout:
                counter += 1
            else:
                vm.stop()
                return (0, "timeout error")
                # raise Exception("симуляция занимает слишком много времени")
            
            # time.sleep(0.25)
            vm.move_mouse_rel(-500, -500)
            vm.screendump("check")
            time.sleep(1)
        
        time.sleep(0.25)
        vm.screendump("result")

        vm.stop()
        
        try:
            # считаем отклонение
            res = get_error_mask(iter.res_path)
        except:
            print("result parse error")
            return (0, "result parse error")
        
        # сохраняем скриншот
        ppm_to_png(iter.res_path, iter.res_path + ".png")
        return res, iter.res_path + ".png"
