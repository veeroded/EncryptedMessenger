import hashlib
import secrets


def hash_data(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def mgf1(seed: int, mask_length: int) -> bytes:
    h_len = hashlib.sha256().digest_size

    if mask_length < 0 or mask_length > (2**32) * h_len:
        raise ValueError("Invlalid mask length")

    output = bytearray()
    counter = 0

    while len(output) < mask_length:
        counter_byte = counter.to_bytes(4, "big")
        output.extend(hash_data(seed + counter_byte))
        counter += 1

    return bytes(output[:mask_length])


def xor_bytes(a: bytes, b: bytes) -> bytes:
    if len(a) != len(b):
        raise ValueError("Inputs must have equal length")

    return bytes(x ^ y for x, y in zip(a, b))


def i2osp(value: int, length: int) -> bytes:
    if value < 0 or value >= 256**length:
        raise ValueError("Integer too large")

    return value.to_bytes(length, "big")


def os2ip(data: bytes) -> int:
    return int.from_bytes(data, "big")


def encode(message: bytes, k: int, label: bytes = b""):
    h_len = hashlib.sha256().digest_size

    if k < 2 * h_len + 2:
        raise ValueError("RSA modulus is too small")

    if len(message) > k - 2 * h_len - 2:
        raise ValueError("Message is too long for RSA-OAEP")

    l_hash = hash_data(label)

    ps_length = k - len(message) - 2 * h_len - 2
    ps = b"\x00" * ps_length
    db = l_hash + ps + b"\x01" + message

    seed = secrets.token_bytes(h_len)

    # Mask the data block
    db_mask = mgf1(seed, k - h_len - 1)
    masked_db = xor_bytes(db, db_mask)

    seed_mask = mgf1(masked_db, h_len)
    masked_seed = xor_bytes(seed, seed_mask)

    return b"\x00" + masked_seed + masked_db


def decode(encoded_message, k, label=b""):
    h_len = hashlib.sha256().digest_size

    if k < 2 * h_len + 2 or len(encoded_message) != k:
        raise ValueError("Invalid encoded message length")

    if encoded_message[0] != 0:
        raise ValueError("Invalid OAEP encoding")

    masked_seed = encoded_message[1 : 1 + h_len]
    masked_db = encoded_message[1 + h_len :]

    seed_mask = mgf1(masked_db, h_len)
    seed = xor_bytes(masked_seed, seed_mask)

    db_mask = mgf1(seed, k - h_len - 1)
    db = xor_bytes(masked_db, db_mask)

    l_hash = hash_data(label)

    if db[:h_len] != l_hash:
        raise ValueError("Invalid OAEP encoding")

    rest = db[h_len:]
    separator = rest.find(b"\x01")

    if separator == -1:
        raise ValueError("Invalid OAEP encoding")

    if any(rest[:separator]):
        raise ValueError("Invalid OAEP encoding")

    return rest[separator + 1 :]


if __name__ == "__main__":
    message = b"Hello, RSA-OAEP!"

    k = 256

    encoded = encode(message, k)
    decoded = decode(encoded, k)

    print("Original:", message)
    print("Decoded: ", decoded)
    print("Match:   ", message == decoded)
