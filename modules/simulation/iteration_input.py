class IterationInput():
    """IterationInput class is meant to be an abstract class,
    only the derived specific classes as Semestr2Input are to be used"""

    def __init__(self, inp:dict):
        self._dict = inp.copy()
        self._list = self._parse_dict_to_list(inp)
        self._bytes = self._parse_dict_to_bytes(inp)

    def as_list(self) -> list:
        """returns the input as list type"""
        return self._list

    def as_dict(self) -> dict:
        """returns the input as dict type"""
        return self._dict

    def as_bytes(self) -> bytes:
        """returns the input as bytes representing the save file"""
        return self._bytes

    def _parse_dict_to_list(self, inp:dict) -> list:
        # implemented at children
        return list(inp)

    def _parse_dict_to_bytes(self, inp:dict):
        # implemented at children
        return bytes(inp)
