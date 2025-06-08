import threading
import concurrent.futures
import queue
from modules.simulation.iteration import Iteration
from modules.vm.semestr2_input import Semestr2Input


class Simulator(threading.Thread):
    """Simulator - класс-поток для управления симуляциями программ.
    каждый запрос расчетов - добавление задачи Iteration в очередь выполнения"""
# =========== control
    def __init__(self):
        super().__init__()

        # список портов 5900-6000
        self._ports = queue.LifoQueue()
        for p in range(6000, 5899, -1):
            self._ports.put(p)

        # лок на файлы дисков
        self._sources_lock = threading.Lock()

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

        if iteration.vnc_port:
            self._ports.put(iteration.vnc_port)

    def _handle_task(self, iteration: Iteration):
        """task handler"""

        port = self._ports.get()
        future = self._iter_executor.submit(iteration.run, port, self._handle_on_done)
        iteration._future = future

# ============ interaction
    def create_task(self, arguments: dict) -> Iteration:
        """puts a job into simulator queue"""

        # cast input type
        if arguments['type'] == "2":
            inp = Semestr2Input(arguments["data"])
        else:
            return None

        # try and return same if exists
        with self._iterations_lock:
            try:
                test_id = Iteration.generate_id(inp)
                return self._iterations[test_id]
            except KeyError:
                # or create and save iteration
                iteration = Iteration(inp, arguments['selected'])
                self._iterations[iteration.id] = iteration

        # config iteration
        iteration._sources_lock = self._sources_lock
        
        print("Created iteration ", iteration.id, iteration)
        self._handle_task(iteration)

        return iteration
    
    def fetch_iteration(self, id:str) -> Iteration | None:
        """retrives an interation from tracker"""
        with self._iterations_lock:
            try:
                return self._iterations[id]
            except KeyError:
                return None
            
