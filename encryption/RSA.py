from PrimeNumbers import twoRandomPrimes
from math import lcm
import OAEP


def keyGen():

    p, q = twoRandomPrimes()

    while p == q:
        p, q = twoRandomPrimes()

    n = p * q
    public = []

    lmbmodnum = lcm(p - 1, q - 1)

    e = 65_537

    public = (n, e)
    private = (n, pow(e, -1, lmbmodnum))

    return public, private


def encrypt(Message: str, pubKey: list[int]) -> int:
    n, e = pubKey
    k = (n.bit_length() + 7) // 8

    message_bytes = Message.encode("utf-16")
    encoded = OAEP.encode(message_bytes, k)

    message_int = OAEP.os2ip(encoded)

    return pow(message_int, e, n)


def decrypt(CiperText: int, privKey: tuple[int, int]) -> int:

    n, d = privKey
    k = (n.bit_length() + 7) // 8

    decrypted_int = pow(CiperText, d, n)
    decoded_bytes = OAEP.i2osp(decrypted_int, k)

    message_bytes = OAEP.decode(decoded_bytes, k)

    return message_bytes.decode("utf-16")


if __name__ == "__main__":
    pub, priv = keyGen()
    enc = encrypt(("The what do you want to encrypt"), pub)
    print(f"the ecrypted text is {enc}")
    print(f"the priv key is {priv}")
    print(decrypt(enc, priv))
