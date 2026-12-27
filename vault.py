"""Password vault: AES-256-GCM, file names hidden, readable only with the password."""
import json, os, struct, uuid
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

DIR = os.path.join(os.path.expanduser("~"), "SI Downloader Vault")
CHUNK = 1 << 20


def _key(password, salt):
    return AESGCM(Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(password.encode()))


def _nonce(i, last):
    return struct.pack(">QI", i, int(last))  # also detects reordered or cut-off files


def exists():
    return os.path.exists(os.path.join(DIR, "check"))


def unlock(password):
    """True for the vault's password. The first call sets it."""
    os.makedirs(DIR, exist_ok=True)
    check = os.path.join(DIR, "check")
    if not exists():
        salt = os.urandom(16)
        with open(check, "wb") as f:
            f.write(salt + _key(password, salt).encrypt(_nonce(0, True), b"ok", None))
        return True
    with open(check, "rb") as f:
        data = f.read()
    try:
        return _key(password, data[:16]).decrypt(_nonce(0, True), data[16:], None) == b"ok"
    except InvalidTag:
        return False


def _read(path, password):
    """Yields the original name, then the file's bytes."""
    with open(path, "rb") as f:
        key, i, last = _key(password, f.read(16)), 0, False
        while not last:
            size, last = struct.unpack(">I?", f.read(5))
            yield key.decrypt(_nonce(i, last), f.read(size), None)
            i += 1


def add(path, password):
    """Encrypts a file into the vault, verifies it, then removes the original."""
    salt = os.urandom(16)
    key = _key(password, salt)
    out = os.path.join(DIR, uuid.uuid4().hex + ".sivault")
    with open(path, "rb") as src, open(out + ".tmp", "wb") as dst:
        dst.write(salt)
        def put(i, data, last):
            sealed = key.encrypt(_nonce(i, last), data, None)
            dst.write(struct.pack(">I?", len(sealed), last) + sealed)
        put(0, os.path.basename(path).encode(), False)
        data, i = src.read(CHUNK), 1
        while True:
            following = src.read(CHUNK)
            put(i, data, not following)
            if not following:
                break
            data, i = following, i + 1
        dst.flush()
        os.fsync(dst.fileno())
    for _ in _read(out + ".tmp", password):
        pass
    os.replace(out + ".tmp", out)
    os.remove(path)
    return out


def name_of(path, password):
    parts = _read(path, password)
    try:
        return next(parts).decode()
    finally:
        parts.close()


def restore(path, password, target):
    parts = _read(path, password)
    name = os.path.basename(next(parts).decode())
    os.makedirs(target, exist_ok=True)
    stem, ext = os.path.splitext(name)
    out, n = os.path.join(target, name), 1
    while os.path.exists(out):
        out, n = os.path.join(target, f"{stem} ({n}){ext}"), n + 1
    try:
        with open(out + ".tmp", "wb") as f:
            for data in parts:
                f.write(data)
        os.replace(out + ".tmp", out)
    finally:
        if os.path.exists(out + ".tmp"):
            os.remove(out + ".tmp")
    os.remove(path)
    return out


def files():
    if not os.path.isdir(DIR):
        return []
    return [os.path.join(DIR, n) for n in sorted(os.listdir(DIR)) if n.endswith(".sivault")]
