from typing import (
    Never,
    Any
)

from ._utils import All
from ._utils.visuals import print_red
from ._pkmn import Pokemon


__all__: All = ['start_io']


def _get_parts(string: str) -> dict[str, Any]:

    result = {
        'name': None,
        'num': None,
        'variant': None
    }

    parts = string.split(';')

    for part in parts:

        try:
            result['num'] = int(part)
        except ValueError:
            pass

    else:
        print_red(f'No matches found for: "{string}"')


def start_io() -> Never:
    while True:
        user_input = input('>>> ')

        try:
            num = int(user_input)
            print(Pokemon(num=num))
        except ValueError:
            pass

        pass
