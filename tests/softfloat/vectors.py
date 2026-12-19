"""Deterministic finite binary32 inputs and host reference results."""
import random
import struct


def bits(x):
    try:
        return struct.unpack(">I", struct.pack(">f", x))[0]
    except OverflowError:
        return 0xff800000 if x < 0 else 0x7f800000


def generate(path):
    rng = random.Random(0xE280)
    def operand():
        word = rng.randrange(1, 0x7f800000) | (rng.randrange(2) << 31)
        return struct.unpack(">f", struct.pack(">I", word))[0]

    with path.open("w") as out:
        for _ in range(128):
            a, b = operand(), operand()
            row = (a, b, a+b, a-b, a*b, a/b)
            print("{" + ", ".join(f"0x{bits(x):08x}UL" for x in row) + "},", file=out)
