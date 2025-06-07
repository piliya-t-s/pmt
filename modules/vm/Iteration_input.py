class Iteration_input():
    """not meant to be used! abstract class for input types"""

    def __init__(self, input:dict):
        self._dict = input.copy()
        self._list = self._parse_data(input)
    
    def as_list(self) -> list:
        return self._list
    
    def as_dict(self) -> dict:
        return self._dict