class IterationInput():
    """IterationInput class is meant to be an abstract class,
    only the derived specific classes as Semestr2Input are to be used"""

    def __init__(self, inp:dict):
        self._dict = inp.copy()
        self._list = self._parse_data(inp)

    def as_list(self) -> list:
        """returns the input as list type
        conversion implemented in _parse_data"""
        return self._list

    def as_dict(self) -> dict:
        """returns the input as dict type"""
        return self._dict

    def _parse_data(self, inp:dict) -> list:
        return list(inp)
