import json
import hashlib
import threading
import time
import concurrent.futures
from modules.vm.sem2_vm import Sem2VM
from modules.eval_graph.eval_graph import get_error_mask, ppm_to_png, is_mostly_black
from modules.vm.iteration_input import IterationInput
from modules.vm.semestr2_input import Semestr2Input


class Iteration:
    """класс, обозначающий одну итерацию работы программы:
    1 набор входных данных -> 1 результат"""

    def __init__(self, inp:IterationInput, target: None | dict):
        self.target = target
        self._future: concurrent.futures.Future = None
        self.vnc_port: str = None
        self._sources_lock: threading.Lock
        self.input = inp

        # задаю айди по входным даным
        self.id = self.generate_id(self.input)

        self.res_path = "scrdumps/" + self.id + "check"


    @staticmethod
    def generate_id(inp:IterationInput) -> str:
        """defines how iteration gets an id, based on input parameters"""
        json_str = json.dumps(inp.as_dict(), sort_keys=True)
        return hashlib.md5(json_str.encode()).hexdigest()[:4]

    def get_result(self) -> tuple[float, str] | Exception:
        """returns the result of iteration or an Excepton"""

        if self._future.done():
            try:
                return self._future.result()
            except Exception as e:
                return e
        else:
            return None

    def get_status(self):
        """return string based on current state of an iteration: 
        done | running | in queue | error"""

        if self._future.exception():
            return "error"
        elif self._future.done():
            return "done"
        elif self._future.running():
            return "running"
        else:
            return "in queue"

    def run(self, port, on_done) -> tuple[float, str]:
        """starts an iteration
        returns either (float, result path)"""
        
        if on_done is None:
            print("no callback specified")

        if not isinstance(self.input, Semestr2Input):
            print("only sem2 supported now, given", type(self.input))
            return None

        self.vnc_port = port

        # ==== config vm
        print(f"[{threading.get_ident()}] starting iteration")

        # json_str = json.dumps(self.input, sort_keys=True)
        # vm_id = hashlib.md5(json_str.encode()).hexdigest()[:4]

        vm = Sem2VM(self.id)
        print(f"[{threading.get_ident()}] initialized VM {vm.id}")

        disk_path = "/tmp/" + vm.id + "disk"
        prog_path = "/tmp/" + vm.id + "prog"
        vm.create_overlay("/drives/msdos_clean.qcow2", disk_path, self._sources_lock)
        vm.create_overlay("/drives/tyag.qcow2", prog_path, self._sources_lock)

        # ==== run vm
        vm.boot(disk_path, prog_path, vmstate="exec:cat /drives/sem2_vm", port=self.vnc_port)
        time.sleep(0.5)
        vm.fill(self.input)

        time.sleep(0.1)
        # сохраняемся
        vm.make_save("last_iteration")
        time.sleep(0.25)

        # ==== start
        vm.start_computing()
        print(f"[{threading.get_ident()}] with {vm.id} started computation")

        # проверяем прошел ли экран загрузки
        vm.screendump("check")
        time.sleep(0.05)

        print(f"[{threading.get_ident()}] with {vm.id} check in {self.res_path}")

        counter = 0
        timeout = 15
        while not is_mostly_black(self.res_path):
            print(f"[{threading.get_ident()}] with {vm.id} \
                  computation timeout: {counter}/{timeout} s")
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


        # считаем отклонение
        res = get_error_mask(self.res_path)

        # сохраняем скриншот
        ppm_to_png(self.res_path, self.res_path + ".png")

        self.vnc_port = None
        on_done(self)
        return res, self.res_path + ".png"
