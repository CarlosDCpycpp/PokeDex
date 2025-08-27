from typing import Callable
from math import isnan

from .visuals import print_red


def index_based(func: Callable):
    def wrapper(self):
        return func(self=self)[self._index]
    return wrapper


def index_based_int(func: Callable):
    def wrapper(self):
        return int(func(self=self)[self._index])
    return wrapper


def avoid_nan(spec):
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            try:
                if isnan(result):
                    return spec
            except TypeError:
                pass
            return result
        return wrapper
    return decorator


def pkmn_type(func: Callable):
    @avoid_nan(None)
    @index_based
    def wrapper(self):
        return func(self)
    return wrapper


def auto_run(func: Callable) -> None:
    func()


def ignore(active: bool) -> Callable:

    def decorator(func: Callable):
        func_name = func.__name__

        if active:
            print_red(f'>>> The function \"{func_name}\" is being ignored and thus returning \"None\".')

        def wrapper(*args, **kwargs):
            return None if active else func(*args, **kwargs)
        return wrapper

    return decorator
