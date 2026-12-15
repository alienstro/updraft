"""Key-name table shared by the actuator. Values are macOS virtual key codes (ANSI layout)."""

from __future__ import annotations

_LETTERS = {
    "a": 0, "s": 1, "d": 2, "f": 3, "h": 4, "g": 5, "z": 6, "x": 7, "c": 8, "v": 9,
    "b": 11, "q": 12, "w": 13, "e": 14, "r": 15, "y": 16, "t": 17, "o": 31, "u": 32,
    "i": 34, "p": 35, "l": 37, "j": 38, "k": 40, "n": 45, "m": 46,
}
_DIGITS = {
    "1": 18, "2": 19, "3": 20, "4": 21, "6": 22, "5": 23, "9": 25, "7": 26, "8": 28, "0": 29,
}
_NAMED = {
    "return": 36, "enter": 76, "tab": 48, "space": 49, "escape": 53,
    # On a Mac keyboard the key labelled "delete" is backspace (51); "delete" here means forward delete.
    "delete": 117, "backspace": 51,
    "up": 126, "down": 125, "left": 123, "right": 124,
    "cmd": 55, "shift": 56, "option": 58, "ctrl": 59, "fn": 63,
    "f1": 122, "f2": 120, "f3": 99, "f4": 118, "f5": 96, "f6": 97,
    "f7": 98, "f8": 100, "f9": 101, "f10": 109, "f11": 103, "f12": 111,
}

KEY_CODES: dict[str, int] = {**_LETTERS, **_DIGITS, **_NAMED}

MODIFIER_KEYS = ("cmd", "shift", "option", "ctrl", "fn")
