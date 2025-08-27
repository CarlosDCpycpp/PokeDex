from __future__ import annotations
from os import path
from typing import (
    overload,
    Generator,
    Final
)
from functools import cache
from webbrowser import open as open_link

# _utils imports
from ._utils import (
    raise_if,
    check_type,
    get_name
)
from ._utils.errors import (
    PokemonNotFound,
    InvalidPokemonVariant
)
from ._utils.decorators import (
    index_based,
    index_based_int,
    avoid_nan,
    pkmn_type,
    auto_run,
    ignore
)

from ._meta import PkmnMeta

try:
    import pandas
except ModuleNotFoundError:
    raise ModuleNotFoundError('Pandas package needed for this package\'s execution.\n'
                              'Install at: https://pypi.org/project/pandas/ \n'
                              'or with the \"pip install pandas\" command on the terminal')


__all__: list[str] = ['Pokemon', '__VERSION__']
__VERSION__: Final[str] = '1.0.0'


class Pokemon:
    __package_directory = path.dirname(__file__)
    __data_path = path.join(__package_directory, 'data', 'Pokedex_Cleaned.csv')  # NOQA

    __data: pandas.DataFrame = pandas.read_csv(
        __data_path,
        encoding='utf-8',
        encoding_errors='ignore'
    )

    __numbers, __names = __data['#'], __data['Name']
    __type1, __type2 = __data['Primary Type'], __data['Secondary Type']
    __bst = __data['Total']
    __hp, __atk, __def = __data['HP'], __data['Attack'], __data['Defense']
    __sp_atk, __sp_def, __spd = __data['Sp.Atk'], __data['Sp.Def'], __data['Speed']
    __variants = __data['Variant']

    __max_number: int = int(__numbers.iloc[-1])
    __pkmn_number_length: int = len(str(__max_number))  # NOQA

    __possible_variants = set([(variant if variant is not None else None) for variant in __variants])
    __possible_types = set([(type if not isinstance(type, float) else None) for type in __type1])

    for_iteration = [index for index, _ in enumerate(__numbers)]

    @cache
    def __init__(self, num: int = None, name: str = None, variant: str | int = None):

        # check
        check_type(num, 'num', int)
        check_type(name, 'name', str)
        check_type(variant, 'variant', str, int)
        assert not (num is None and name is None), 'Parameters \"num\" and \"name\" must not be both \"None\"'
        raise_if(
            InvalidPokemonVariant,
            ((variant is not None) and
             (variant not in Pokemon.__possible_variants) and
             isinstance(variant, str)),
            f'Invalid pokemon variant: {variant}.'
        )
        raise_if(
            InvalidPokemonVariant,
            isinstance(variant, int) and (variant < 0),
            f'Invalid pokemon variant index: {variant}.'
        )

        self.__name = name
        self.__number = num
        self.__variant = variant

        # get index
        index_options = []
        index_flag: bool = False

        if self.__name is not None:
            for index, pkmn_name in enumerate(Pokemon.__names):  # NOQA
                if pkmn_name.lower() == self.__name.lower():
                    index_options.append(index)
                    index_flag = True

        elif self.__number is not None:
            raise_if(
                PokemonNotFound,
                not (0 < self.__number <= Pokemon.__max_number),
                message=f'Pokemon number must be above 0 and less than or equal to {Pokemon.__max_number}.'
            )

            for index, pkmn_num in enumerate(Pokemon.__numbers):  # NOQA
                if pkmn_num == self.__number:
                    index_options.append(index)
                    index_flag = True

        else:  # this should be unreachable
            raise PokemonNotFound

        raise_if(PokemonNotFound, not index_flag)

        # handle variants
        if variant is None:
            raise_if(PokemonNotFound, not index_options)
            self._index = index_options[-1]

        else:
            if isinstance(variant, str):
                for index in index_options:
                    if not isinstance(Pokemon.__variants[index], float):
                        if Pokemon.__variants[index].lower() == variant.lower():
                            self._index = index
                            break
                else:
                    raise InvalidPokemonVariant

            elif isinstance(variant, int):
                try:
                    self._index = index_options[variant]
                except IndexError:
                    raise InvalidPokemonVariant

    @staticmethod
    @cache
    def _index_init(index: int) -> Pokemon:
        assert 0 <= index <= Pokemon.for_iteration[-1], f'Index: \"{index}\" out of range.'
        return Pokemon(
            num=int(Pokemon.__numbers[index]),
            name=Pokemon.__names[index],
            variant=(Pokemon.__variants[index] if not isinstance(Pokemon.__variants[index], float) else None)
        )

    @property
    def more_info(self) -> str:
        return f'https://www.pokemon.com/us/pokedex/{self.name.lower()}'

    def see_more_info(self) -> None:
        open_link(self.more_info)

    @property
    def picture(self) -> str:
        index = str(self.number)
        if not len(index) in [3, 4]:
            index = ('0' * (3 - len(index))) + index
        return f'https://www.pokemon.com/static-assets/content-assets/cms2/img/pokedex/full/{index}.png'

    def see_picture(self) -> None:
        open_link(self.picture)

    @property
    @index_based
    def name(self) -> str:
        return Pokemon.__names

    @property
    @index_based
    def number(self) -> int:
        return Pokemon.__numbers

    @property
    def __number_str(self) -> str:
        return f'#{'0' * (4 - len(str(self.number))) + str(self.number)}'

    @property
    @avoid_nan('Base Form')
    @index_based
    def variant(self) -> str:
        return Pokemon.__variants

    @property
    @pkmn_type
    def type1(self) -> str:
        return Pokemon.__type1

    @property
    @pkmn_type
    def type2(self) -> str:
        return Pokemon.__type2

    @property
    def types(self) -> dict[int, str | None]:
        return {1: self.type1, 2: self.type2}

    def get_type(self, type_index: int = None) -> str | tuple[str, str]:
        raise_if(
            IndexError,
            type_index not in [0, 1, 2, None],
            message=f'Invalid index: {type_index}.'
        )

        if isinstance(type_index, int):
            return self.types[type_index if type_index != 0 else 1]
        elif type_index is None:
            return self.type1, self.type2

    @property
    @index_based_int
    def bst(self) -> int:
        return Pokemon.__bst

    @property
    @index_based_int
    def hp(self) -> int:
        return Pokemon.__hp

    @property
    @index_based_int
    def attack(self) -> int:
        return Pokemon.__atk

    @property
    @index_based_int
    def defense(self) -> int:
        return Pokemon.__def

    @property
    @index_based_int
    def sp_attack(self) -> int:
        return Pokemon.__sp_atk

    @property
    @index_based_int
    def sp_defense(self) -> int:
        return Pokemon.__sp_def

    @property
    @index_based_int
    def speed(self) -> int:
        return Pokemon.__spd

    @property
    def stats(self) -> dict[str, int]:
        return {
            'hp': self.hp,
            'atk': self.attack,
            'def': self.defense,
            'sp atk': self.sp_attack,
            'sp def': self.sp_defense,
            'spd': self.speed,
            'bst': self.bst
        }

    @property
    def statistics(self) -> dict:
        return {
            'number': self.number,
            'name': self.name,
            'variant': self.variant,

            'type 1': self.type1,
            'type 2': self.type2,

            **self.stats,

            'picture': self.picture,
            'info': self.more_info
        }

    @property
    def __stat_strs(self) -> dict:
        return {('hp', 'health points'): f'Hp: {self.hp}',
                ('atk', 'attack'): f'Attack: {self.attack}',
                ('def', 'defense'): f'Defense: {self.defense}',
                ('sp_a', 'special_attack'): f'Special Attack: {self.sp_attack}',
                ('sp_d', 'special_defense'): f'Special Defense: {self.sp_defense}',
                ('spd', 'speed'): f'Speed: {self.speed}'}

    @property
    def __stat_info(self) -> dict[str, int]:
        return {'hp': self.hp, 'atk': self.attack, 'def': self.defense,
                'sp_a': self.sp_attack, 'sp_d': self.sp_defense, 'spd': self.speed}

    def __str__(self) -> str:
        return f'{self.__number_str} {self.name} {self.variant}'

    def __repr__(self) -> str:
        return str(self)

    def __hash__(self):
        return hash((self.number, self.name, self.variant))

    def __iter__(self) -> Generator[int]:
        for stat in self.stats:
            yield stat

    def __dict__(self):
        pass

    def __eq__(self, other: Pokemon) -> bool:
        return True if self._index == other._index else False

    def __ne__(self, other):
        return ~(self == other)

    def __getitem__(self, item: str | int) -> str | int:
        if isinstance(item, int):
            return self.get_type(item)
        elif isinstance(item, str):
            result = self.__stat_info.get(item.lower().replace(' ', '_').strip('_'), None)
            raise_if(
                IndexError,
                result is None,
                message=f'Invalid stat {item}.'
            )
        else:
            raise ValueError(f'Invalid item type {type(item)}')
        return result

    def __format__(self, format_spec: str) -> str:
        key_word, *rest = format_spec.lower().strip().split(' ')

        output = ''
        match key_word:
            case 'stats':
                for _, stat_str in self.__stat_strs.items():
                    output += f'{stat_str}; '
                output = output[:-2]

            case 'stat':
                for keys, stat_string in self.__stat_strs.items():
                    for stat in rest:
                        for key in keys:
                            if key == stat:
                                output += f'{stat_string}; '
                output = output[:-2]

            case 'number' | 'index':
                output = self.__number_str

            case 'bst':
                output = str(self.bst)

            case 'type':
                if not rest:
                    output = f'{self.type1} {self.type2}'
                else:
                    for type_index in rest:
                        if index := int(type_index) in [1, 2]:
                            output += self.get_type(index)

            case '':
                raise ValueError(f'Empty string passed as a specifier.')
            case _:
                raise ValueError(f'Unknown specifier: {format_spec}.')

        return output

    @staticmethod
    @overload
    @ignore(True)
    def get(name: str) -> Pokemon:
        return Pokemon(name=name)

    @staticmethod
    @overload
    @ignore(True)
    def get(num: int) -> Pokemon:
        return Pokemon(num=num)

    @staticmethod
    @ignore(True)
    def get(__variant: str) -> list[Pokemon] | Pokemon:
        variant_pkmn_indexes = []  # NOQA
        variant = __variant if __variant.lower().strip() not in ['', 'base form', 'base'] else 'nan'
        for index, variant_ in enumerate(Pokemon.__variants):
            if variant == variant_.lower().strip():
                variant_pkmn_indexes.append(index)
        result = [Pokemon(index) for index in variant_pkmn_indexes]
        if result:
            return result if len(result) != 1 else result[0]
        raise InvalidPokemonVariant

    @staticmethod
    @ignore(True)
    def find(
            type1: str = None,
            type2: str = None,
            hp: int = None,
            attack: int = None,
            defense: int = None,
            sp_attack: int = None,
            sp_defense: int = None,
            speed: int = None,
            bst: int = None,
            variant: str = None
    ) -> Pokemon | list[Pokemon]:

        specs: list = [
            type1, type2,
            hp, attack, defense,
            sp_attack, sp_defense, speed,
            bst
        ]
        while None in specs:
            specs.remove(None)
        assert specs, 'At least one specifier must be passed as an argument.'

        index_options: list = []

        for index in Pokemon.for_iteration:
            spec_check_table: dict = {
                type1: Pokemon.__type1[index],
                type2: Pokemon.__type2[index],
                hp: Pokemon.__hp[index],
                attack: Pokemon.__atk[index],
                defense: Pokemon.__def[index],
                sp_attack: Pokemon.__sp_atk[index],
                sp_defense: Pokemon.__sp_def[index],
                speed: Pokemon.__spd[index],
                variant: Pokemon.__variants[index]
            }

            option_flag: bool = True
            for spec, spec_guess in spec_check_table.items():
                if spec != spec_guess and spec is not None:
                    option_flag = False
            if option_flag:
                index_options.append(index)

        raise_if(PokemonNotFound, index_options)

        pkmn_options: list = []  # NOQA
        for index in index_options:
            pkmn_options.append(Pokemon._index_init(index))

        return pkmn_options if len(pkmn_options) != 1 else pkmn_options[0]

    @classmethod
    @property
    def all(cls) -> list[Pokemon]:  # NOQA
        return [cls._index_init(i) for i in cls.for_iteration]
