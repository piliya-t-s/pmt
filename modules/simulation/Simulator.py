import threading
import logging
import concurrent.futures
from pathlib import Path
from modules.vm.vm_manager import VMManager
from modules.vm.vmconfig import VMConfig
from modules.simulation.iteration import Iteration
from modules.simulation.semestr2_input import Semestr2Input
from modules.simulation.iteration_input import IterationInput

logger = logging.getLogger(__name__)

class Simulator(threading.Thread):
    """Simulator - класс-поток для управления симуляциями программ.
    каждый запрос расчетов - добавление задачи Iteration в очередь выполнения"""
# =========== control
    def __init__(self, vmmng:VMManager):
        super().__init__()
        self.vm_manager = vmmng
        self.default_img_conf: VMConfig

        # трекер итераций
        self._iterations_lock = threading.Lock()
        self._iterations = {}

        # флаг остановки потока класса
        self._stop = threading.Event()
        self._stop.clear()

        # экзекутор
        self._iter_executor = concurrent.futures.ThreadPoolExecutor(max_workers=10)

        logger.info("Started Simulator thread")


    def stop(self):
        """останавливает выполнение потока класса"""
        logger.info("Stopping the Simulator thread")
        self._iter_executor.shutdown(cancel_futures=True)
        self._stop.set()

# ============ event loop
    def run(self):
        """thread event loop"""

        while not self._stop.is_set():
            pass

    def _handle_on_done(self, iteration:Iteration):
        """callback for finished iterations"""
        #  later.
        return iteration

    def _handle_task(self, iteration: Iteration):
        """task handler"""

        iteration.execute(self._iter_executor, self._handle_on_done)

# ============ interaction
    def _parse_input(self, arguments:dict) -> IterationInput:
        # arguments: {type:..., data:Input}
        # cast input type
        if arguments['type'] == "2":
            inp = Semestr2Input(arguments["data"])
        else:
            logger.debug("Received not sem2 input")
            return None

        return inp

    def export_input(self, data:dict, path:str):
        """creates a file on `path` that is the save file
        for corresponding program input"""

        inp = self._parse_input(data)
        res = inp.as_bytes()

        try:
            with open(path, "wb") as f:
                f.write(res)
            return str(path)
        except Exception as e:
            logger.error("Error exporting to file %s", str(e), exc_info=True)
            return None

    def submit_iteration(self, arguments: dict) -> Iteration:
        """puts a job into simulator queue"""

        inp = self._parse_input(arguments)

        with self._iterations_lock:
            try:
                # try and return same if exists
                test_id = Iteration.generate_id(inp)
                res = self._iterations[test_id]
                logger.debug("Returned an existing iteration on submit %s", test_id)
                return res
            except KeyError:
                # or create and save iteration
                iteration = Iteration(inp, self.vm_manager)
                logger.debug("Created iteration %s", iteration.id)
                self._iterations[iteration.id] = iteration

        self._handle_task(iteration)

        return iteration

    def fetch_iteration(self, _id:str) -> Iteration | None:
        """retrives an iteration from tracker"""

        with self._iterations_lock:
            try:
                return self._iterations[_id]
            except KeyError:
                return None
