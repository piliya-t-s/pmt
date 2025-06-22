import threading
import concurrent.futures
from modules.vm.vm_manager import VMManager
from modules.vm.vmconfig import VMConfig
from modules.simulation.iteration import Iteration
from modules.simulation.semestr2_input import Semestr2Input
# from modules.simulation.iteration_input import IterationInput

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


    def stop(self):
        """останавливает выполнение потока класса"""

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
    def submit_iteration(self, arguments: dict) -> Iteration:
        """puts a job into simulator queue"""

        # cast input type
        if arguments['type'] == "2":
            inp = Semestr2Input(arguments["data"])
        else:
            return None

        with self._iterations_lock:
            try:
                # try and return same if exists
                test_id = Iteration.generate_id(inp)
                return self._iterations[test_id]
            except KeyError:
                # or create and save iteration
                iteration = Iteration(inp, self.vm_manager)
                self._iterations[iteration.id] = iteration

        print("Created iteration ", iteration.id, iteration)
        self._handle_task(iteration)

        return iteration

    def fetch_iteration(self, _id:str) -> Iteration | None:
        """retrives an iteration from tracker"""

        with self._iterations_lock:
            try:
                return self._iterations[_id]
            except KeyError:
                return None
