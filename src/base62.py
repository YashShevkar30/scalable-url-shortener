"""Base62 Encode/Decode scaling logic."""
import string

ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase
BASE = len(ALPHABET)

def encode(num: int) -> str:
    """Encode an integer to Base62."""
    if num == 0:
        return ALPHABET[0]
    res = []
    while num > 0:
        num, rem = divmod(num, BASE)
        res.append(ALPHABET[rem])
    return "".join(reversed(res))

def decode(string: str) -> int:
    """Decode a Base62 string back to an integer."""
    num = 0
    for char in string:
        num = num * BASE + ALPHABET.index(char)
    return num
