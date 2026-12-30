import hashlib
import hmac
import secrets
import timeit

COST = {"n": 2**17, "r": 8, "p": 1}  # each guess needs 128 MiB of memory


def slow_hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, maxmem=200 * 1024**2, **COST)


def protect(password: str) -> tuple[bytes, bytes]:
    """Return a new salt and the hash. Store both."""
    if len(password) < 8:
        raise ValueError("a password needs at least 8 characters")
    salt = secrets.token_bytes(16)
    return salt, slow_hash(password, salt)


def matches(password: str, salt: bytes, stored: bytes) -> bool:
    return hmac.compare_digest(slow_hash(password, salt), stored)


if __name__ == "__main__":
    ana, ben = protect("robin2026"), protect("robin2026")
    print("same password, same hash?", ana[1] == ben[1])
    print("right password:", matches("robin2026", *ana), "| wrong password:", matches("robin2025", *ana))

    fast = min(timeit.repeat(lambda: hashlib.sha256(b"robin2026").digest(), number=10_000)) / 10_000
    slow = min(timeit.repeat(lambda: protect("robin2026"), number=1, repeat=3))
    print(f"one scrypt takes as long as {slow / fast:,.0f} sha256")

    try:
        hashlib.scrypt(b"robin2026", salt=ana[0], **COST)
    except ValueError as error:
        print("without maxmem:", error)
    try:
        hmac.compare_digest("Zoë", "Zoë")
    except TypeError as error:
        print("compare_digest:", error)
