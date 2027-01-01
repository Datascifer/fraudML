"""Small checked interface to system libsodium; never implement curve arithmetic."""
import ctypes as C
import ctypes.util
import hashlib
import secrets

LIB = ctypes.util.find_library("sodium")
if not LIB:
    raise RuntimeError("libsodium with Ristretto255 required")
S = C.CDLL(LIB)
S.sodium_init.restype = C.c_int
if S.sodium_init() < 0:
    raise RuntimeError("sodium initialization failed")
ORDER = 2**252 + 27742317777372353535851937790883648493
ZERO = bytes(32)
for name,n in (("crypto_core_ristretto255_from_hash",2),("crypto_core_ristretto255_add",3),
               ("crypto_core_ristretto255_sub",3),("crypto_scalarmult_ristretto255",3),
               ("crypto_scalarmult_ristretto255_base",2),("crypto_core_ristretto255_is_valid_point",1)):
    fn=getattr(S,name);fn.argtypes=[C.c_void_p]*n;fn.restype=C.c_int

def call(name,*args):
    out=C.create_string_buffer(32)
    if getattr(S,name)(out,*args)!=0:raise ValueError("invalid group operation")
    return out.raw

def scalar(n):
    if type(n) is not int or not 0<=n<ORDER:raise ValueError("noncanonical scalar")
    return n.to_bytes(32,"little")

def decode_scalar(raw):
    if type(raw) is not bytes or len(raw)!=32:raise ValueError("scalar width")
    n=int.from_bytes(raw,"little")
    scalar(n);return n

def point(p):
    if type(p) is not bytes or len(p)!=32 or S.crypto_core_ristretto255_is_valid_point(p)!=1:
        raise ValueError("invalid Ristretto encoding")
    return p

def base(n):
    d=scalar(n)
    return ZERO if n==0 else call("crypto_scalarmult_ristretto255_base",d)

def mul(n,p):
    d=scalar(n);point(p)
    return ZERO if n==0 or p==ZERO else call("crypto_scalarmult_ristretto255",d,p)

def add(a,b):return call("crypto_core_ristretto255_add",point(a),point(b))
def sub(a,b):return call("crypto_core_ristretto255_sub",point(a),point(b))
def random_scalar():return secrets.randbelow(ORDER)
def hash_scalar(data):return int.from_bytes(hashlib.sha512(data).digest(),"little")%ORDER

G=base(1)
H=call("crypto_core_ristretto255_from_hash",hashlib.sha512(b"ATLAS-M5-independent-H-v1").digest())
if H in (ZERO,G):raise RuntimeError("invalid domain generator")

def commit(value,blind):return add(base(value),mul(blind,H))
