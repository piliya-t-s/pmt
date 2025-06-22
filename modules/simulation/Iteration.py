import json
import hashlib
import threading
import time
import concurrent.futures
from pathlib import Path
from typing import Callable
from modules.vm.vm_manager import VMManager
from modules.eval_graph.eval_graph import get_error_mask, ppm_to_png, is_mostly_black
from modules.simulation.iteration_input import IterationInput
from modules.simulation.semestr2_input import Semestr2Input

def hover_to_modelirovanie(vm):
    """наводит мышку на кнопку Моделирование"""
    vm.move_mouse_rel(-1000, -1000)
    time.sleep(0.02)
    vm.move_mouse_rel(50, 0)
    time.sleep(0.02)

def start_computing(vm):
    """запускает симуляцию в программе"""

    time.sleep(0.025)
    hover_to_modelirovanie(vm)
    time.sleep(0.025)
    vm.l_click()
    time.sleep(0.025)
    vm.move_mouse_rel(0, 36)
    time.sleep(0.025)
    vm.l_click()
    time.sleep(0.025)
    vm.send_key(['kp_enter'])
    time.sleep(0.025)


class Iteration:
    """класс, обозначающий одну итерацию работы программы:
    1 набор входных данных -> 1 результат"""

    def __init__(self, inp:IterationInput, mng:VMManager):
        self._future: concurrent.futures.Future = None
        self.vnc_port: str = None
        self._done_callback: Callable
        self._sources_lock: threading.Lock
        self.input = inp
        self._mng = mng

        # задаю айди по входным даным
        self.id = self.generate_id(self.input)

        self.res_path = "scrdumps/" + self.id + "check"

    @staticmethod
    def generate_id(inp:IterationInput) -> str:
        """defines how iteration gets an id, based on input parameters"""
        json_str = json.dumps(inp.as_dict(), sort_keys=True)
        return hashlib.md5(json_str.encode()).hexdigest()[:4]

    # ======= query state
    def get_result(self) -> tuple[float, str] | Exception:
        """returns the result of iteration or an Excepton"""

        if self._future.done():
            try:
                return self._future.result()
            except Exception as e: # pylint: disable=broad-exception-caught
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

    # ========== execute
    def execute(self, executor:concurrent.futures.Executor,
                on_done:Callable[[],'Iteration']) -> None:
        """sumbits Iteration to Executor"""

        self._future = executor.submit(self._run)
        self._done_callback = on_done

    def _run(self) -> tuple[float, str]:
        """starts an iteration
        returns either (float, result path)"""

        if not isinstance(self.input, Semestr2Input):
            print("only sem2 supported now, given", type(self.input))
            return None

        print(f"[{threading.get_ident()}] starting iteration")

        # create ISO
        tmp = Path('/tmp') / "iters"/ self.id
        tmp.mkdir(parents=True, exist_ok=True)

        inp = tmp / "DEFAULT.TLD"
        with open(str(inp), "wb") as f:
            f.write(self.input.as_bytes())

        ini = tmp / "TL.INI"
        with open(str(ini), 'w', encoding='utf-8') as f:
            f.write("[Configuration]\n")
            f.write("Last name=D:\\DEFAULT.TLD")

        sources = Path('/tyagunov_sources/tl')
        iso = tmp / "inp.ISO"

        self._mng.create_iso([sources, inp, ini], iso)
        print(f"[{threading.get_ident()}] created ISO input {iso}")

        # ==== config vm
        # default vm
        conf = self._mng.default_config()
        conf.enable_vnc()
        # mount iso + start running
        conf.add_cd(str(iso))
        vm = self._mng.get_vm(conf)

        print(f"[{threading.get_ident()}] initialized VM {vm.id}")

        # обновляем сд
        time.sleep(0.5)
        vm.send_key('cd')
        vm.send_key(['tab'])
        vm.send_key(['kp_enter'])

        # открываем тягунова
        time.sleep(0.5)
        vm.send_key('2sem')
        vm.send_key(['tab'])
        vm.send_key(['kp_enter'])

        # сохраняемся
        time.sleep(2)
        vm.make_save("last_iteration")
        time.sleep(1)

        # запускаем расчет в тягунове
        start_computing(vm)
        print(f"[{threading.get_ident()}] Iteration {self.id} with VM {vm.id} started computation")

        # проверяем прошел ли экран загрузки
        vm.screendump(self.res_path)
        time.sleep(0.05)

        print(f"[{threading.get_ident()}]: Iteration {self.id} check in {self.res_path}")

        counter = 0
        timeout = 15
        while not is_mostly_black(self.res_path):
            print(f"[{threading.get_ident()}] Iteration {self.id} with {vm.id} \
                  computation timeout: {counter}/{timeout} s")
            if counter < timeout:
                counter += 1
            else:
                vm.stop()
                return (-1, "timeout error")
                # raise Exception("симуляция занимает слишком много времени")

            time.sleep(0.05)
            vm.move_mouse_rel(-500, -500)
            time.sleep(0.05)
            vm.screendump(self.res_path)
            time.sleep(0.85)

        vm.stop()


        # # считаем ошибку
        res = get_error_mask(self.res_path)

        # # сохраняем скриншот
        ppm_to_png(self.res_path, self.res_path + ".png")

        return res, self.res_path + ".png"
