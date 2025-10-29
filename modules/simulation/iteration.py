import json
import hashlib
import threading
import time
import concurrent.futures
import logging
from pathlib import Path
from typing import Callable
from modules.vm.vm_manager import VMManager
from modules.eval_graph.eval_graph import get_error_mask, ppm_to_png, is_mostly_black, ppm_to_bytes
from modules.simulation.iteration_input import IterationInput
from modules.simulation.semestr2_input import Semestr2Input

logger = logging.getLogger(__name__)

# def hover_to_modelirovanie(vm):
#     """наводит мышку на кнопку Моделирование"""
#     vm.move_mouse_rel(-1000, -1000)
#     time.sleep(0.2)
#     vm.move_mouse_rel(50, 0)
#     time.sleep(0.22)

# def start_computing(vm):
#     """запускает симуляцию в программе"""

#     time.sleep(0.35)
#     hover_to_modelirovanie(vm)
#     time.sleep(0.35)
#     vm.l_click()
#     time.sleep(0.35)
#     vm.move_mouse_rel(0, 36)
#     time.sleep(0.35)
#     vm.l_click()
#     time.sleep(0.35)
#     vm.send_key(['kp_enter'])
#     time.sleep(0.35)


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
        Path("shared/scrdumps/").mkdir(parents=True, exist_ok=True)
        self.res_path = "shared/scrdumps/" + self.id + "check"
        self.interactive = False

    @staticmethod
    def generate_id(inp:IterationInput) -> str:
        """defines how iteration gets an id, based on input parameters"""
        json_str = json.dumps(inp.dict, sort_keys=True)
        return hashlib.md5(json_str.encode()).hexdigest()[:4]

    # ======= query state
    def get_status(self) -> str:
        """return a name for current state of an iteration: 
        done | running | in queue | error"""
        if self._future.done():
            if self._future.exception():
                return "error"
            return "done"
        elif self._future.running():
            return "running"
        else:
            return "in queue"

    def get_result(self) -> tuple[float, str] | Exception:
        """returns 
        result of iteration if executed correctly.
        Exception, if there were any,
        None, if the Iteration has not finished yet."""

        if self.get_status() == "done":
            try:
                return self._future.result()
            except Exception as e: # pylint: disable=broad-exception-caught
                return e
        else:
            return None
    # ========== execute

    def save_result_screen(self, dest:str) -> str|None:
        """save result image to `dest` as a png"""

        if self.get_status() != "done":
            return None

        dest_path = Path(dest)
        if dest_path.is_dir():
            dest_path = dest_path / (self.id + ".png")

        # сохраняем скриншот
        write_success = ppm_to_png(self.res_path, dest_path)
        if not write_success:
            logger.error("Error exporting a screenshot: %s", dest_path)
            return None

        return str(dest_path)

    def get_result_screen(self) -> bytes:
        """save result image to `dest` as a png"""

        if self.get_status() != "done":
            return None

        res = ppm_to_bytes(self.res_path)

        return res

    def execute(self, executor:concurrent.futures.Executor,
                on_done:Callable[[],'Iteration']) -> None:
        """sumbits Iteration to Executor"""

        if self.interactive:
            self._future = executor.submit(self._run_interactive)
        else:
            self._future = executor.submit(self._run)
        self._done_callback = on_done

    def _run_interactive(self):
        logger.info("Iteration %s started executing", self.id)

        # create ISO
        tmp = Path('/tmp') / "iters"/ self.id
        tmp.mkdir(parents=True, exist_ok=True)

        inp = tmp / "DEFAULT.TLD"
        with open(str(inp), "wb") as f:
            f.write(self.input.bytes)

        ini = tmp / "TL.INI"
        with open(str(ini), 'w', encoding='utf-8') as f:
            f.write("[Configuration]\n")
            f.write("Last name=D:\\DEFAULT.TLD")

        sources = Path('/tyagunov_sources/tl')
        iso = tmp / "inp.ISO"

        self._mng.create_iso([sources, inp, ini], iso)
        logger.debug("Iteration %s created ISO input %s", self.id, str(iso))

        # ==== config vm
        # default vm
        conf = self._mng.default_config()
        conf.enable_vnc()
        # mount iso + start running
        conf.add_cd(str(iso))

        vm = self._mng.get_vm(conf)
        self.vnc_port = vm.vnc_port
        logger.debug("Iteration %s initialized VM %s", self.id, vm.id)

        # обновляем сд
        time.sleep(0.05)
        vm.send_key('cd')
        time.sleep(0.05)
        vm.send_key(['tab'])
        time.sleep(0.05)
        vm.send_key(['kp_enter'])

        # открываем тягунова
        time.sleep(0.5)
        vm.send_key('2sem')
        time.sleep(0.25)
        vm.send_key(['tab'])
        time.sleep(0.25)
        vm.send_key(['kp_enter'])

        # сохраняемся
        time.sleep(15)
        # long in prod
        vm.make_save("last_iteration")
        time.sleep(1500)

        return 0, 'done'

    def _run(self) -> tuple[float, str]:
        """starts an iteration
        returns either (float, result path)"""

        if not isinstance(self.input, Semestr2Input):
            logger.warning("only sem2 supported now, given %s", str(type(self.input)))
            return None

        
        logger.info("Iteration %s started executing", self.id)

        # create ISO
        tmp = Path('/tmp') / "iters"/ self.id
        tmp.mkdir(parents=True, exist_ok=True)

        inp = tmp / "DEFAULT.TLD"
        with open(str(inp), "wb") as f:
            f.write(self.input.bytes)

        ini = tmp / "TL.INI"
        with open(str(ini), 'w', encoding='utf-8') as f:
            f.write("[Configuration]\n")
            f.write("Last name=D:\\DEFAULT.TLD")

        sources = Path('/tyagunov_sources/tl')
        iso = tmp / "inp.ISO"

        self._mng.create_iso([sources, inp, ini], iso)
        logger.debug("Iteration %s created ISO input %s", self.id, str(iso))

        # ==== config vm
        # default vm
        conf = self._mng.default_config()
        conf.enable_vnc()
        # mount iso + start running
        conf.add_cd(str(iso))

        vm = self._mng.get_vm(conf)
        self.vnc_port = vm.vnc_port
        logger.debug("Iteration %s initialized VM %s", self.id, vm.id)

        # обновляем сд
        time.sleep(0.05)
        vm.send_key('cd')
        time.sleep(0.05)
        vm.send_key(['tab'])
        time.sleep(0.05)
        vm.send_key(['kp_enter'])

        # открываем тягунова
        time.sleep(0.5)
        vm.send_key('2sem')
        time.sleep(0.25)
        vm.send_key(['tab'])
        time.sleep(0.25)
        vm.send_key(['kp_enter'])

        # сохраняемся
        time.sleep(15)
        # long in prod
        vm.make_save("last_iteration")

        # запускаем расчет в тягунове
        # start_computing(vm)
        vm.send_key(['f9'])
        time.sleep(0.25)
        vm.send_key(['kp_enter'])
        time.sleep(0.25)
        logger.info("Iteration %s with VM %s started computation", self.id, vm.id)
        # проверяем прошел ли экран загрузки
        vm.screendump(self.res_path)
        time.sleep(0.05)

        logger.debug("Iteration %s check in %s", self.id, self.res_path)

        counter = 0
        timeout = 35
        while not is_mostly_black(self.res_path):
            logger.debug("Iteration %s with %s \
                  computation time: %i/%i s", self.id, vm.id, counter, timeout)
            if counter < timeout:
                counter += 1
            else:
                vm.stop()
                logger.error("Iteration %s timeout error", self.id)
                # return (-1, "timeout error")
                # не уверен но так легче ловить ошибку
                # все таки если таймаут то итерация не получилась
                raise Exception("Simulation timeout")

            time.sleep(0.05)
            vm.move_mouse_rel(-500, -500)
            time.sleep(0.05)
            vm.screendump(self.res_path)
            time.sleep(0.85)
        
        # wait a bit more if check caught image mid drawing
        time.sleep(0.1)
        vm.screendump(self.res_path)
        vm.stop()


        # # считаем ошибку
        if self.input.dict["Тип траектории"] == 1:
            try:
                res = get_error_mask(self.res_path)
            except Exception:
                res = -1
        else:
            res = -1
            
        logger.debug("Iteration %s got result %f", self.id, res)


        return res, self.res_path
