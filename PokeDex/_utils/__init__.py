from typing import (
    NoReturn,
    Any,
    Final
)


Check = NoReturn | None
All = Final[list[str]]


def raise_if(error: type[Exception], condition, message: str = None) -> Check:
    if condition:
        raise error(message) if message is not None else error()


def check_type(variable: Any, variable_name: str = None, *types: type) -> Check:
    raise_if(
        ValueError,
        not (isinstance(variable, tuple(types)) or variable is None),
        f'Variable \"{variable_name}\" must either be in {types} or a \"{type(None)}\", not a \"{type(variable)}\".'
    )


def get_name(var: Any) -> str | None:
    for name, value in globals().items():
        try:
            if value == var:
                return name
        finally:
            continue


def remove_vowels(string: str) -> str:
    result = string
    vowels = ['a', 'e', 'i', 'o', 'u']
    for vowel in vowels:
        result = result.replace(vowel, '')
    return result
