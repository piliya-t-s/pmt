# Iteration = {
#     "id": str, # hex от входных данных
#     "type": 1 | 2 | 3, # вариант проги (семестр)
#     "data": Semestr2_data,
#     "target": {str: [float] } # переменные для перебора
#     "_future": concurrent.futures.Future
#     get_result()
# }

import json
import hashlib
import threading


class Iteration:
    def __init__(self, data: dict, target: None | dict):
        self._lock = threading.Lock()
        self.data = data
        
        self.type = 2 # семестр
        
        # задаю айди по входным даным
        json_str = json.dumps(data, sort_keys=True)
        self.id = hashlib.md5(json_str.encode()).hexdigest()[:4]

        self.target = target
        self._future = None
        self._iters = []

    def get_result(self):
        if self._future.done():
            return self._future.result()
        else:
            return None
