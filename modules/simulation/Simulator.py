from modules.simulation.Iteration import Iteration
from modules.vm.Semestr2Input import Semestr2Input

import threading
import concurrent.futures
import queue


class Simulator(threading.Thread):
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

    def _handle_on_done(self, iter:Iteration):
        """callback for finished iterations"""

        if iter.vnc_port:
            self._ports.put(iter.vnc_port)

    def _handle_task(self, iter: Iteration):
        """task handler"""

        port = self._ports.get()
        future = self._iter_executor.submit(iter.run, port, self._handle_on_done)
        iter._future = future

    # ============ interaction
    def create_task(self, arguments: dict) -> Iteration:
        """puts a job into simulator queue"""

        # cast input type
        if arguments['type'] == "2":
            inp = Semestr2Input(arguments["data"])

        with self._iterations_lock:
            try:
                # try and return same if exists
                test_id = Iteration._generate_id(inp)
                return self._iterations[test_id]
            except KeyError:
                # or create and save iteration
                iter = Iteration(inp, arguments['selected'])
                self._iterations[iter.id] = iter

        # config iter
        iter._sources_lock = self._sources_lock
        
        print("Created iteration ", iter.id, iter)
        self._handle_task(iter)

        return iter
    
    def fetch_iteration(self, id:str) -> Iteration:
        """retrives an interation from tracker"""
        with self._iterations_lock:
            # try:
            #     return self._iterations[id]
            # except KeyError:
            #     return None
            return self._iterations[id]