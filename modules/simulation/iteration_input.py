import copy

class IterationInput():
    """IterationInput class is meant to be an abstract class,
    only the derived specific classes as Semestr2Input are to be used"""
    def __init__(self, inp:dict | list | bytes):
        if isinstance(inp, dict):
            self.dict = copy.deepcopy(inp)
        elif isinstance(inp, bytes):
            self.dict = self._from_bytes(inp)
        elif isinstance(inp, list):
            self.dict = self._from_list(inp)

        self.bytes = self.to_bytes(self.dict)
        self.list = self.to_bytes(self.dict)

    @staticmethod
    def to_list(inp:dict) -> list:
        return

    @staticmethod
    def to_bytes(inp:dict) -> bytes:
        return

    @staticmethod
    def _from_bytes(inp:bytes) -> bytes:
        return

    @staticmethod
    def _from_list(inp:list) -> dict:
        return
