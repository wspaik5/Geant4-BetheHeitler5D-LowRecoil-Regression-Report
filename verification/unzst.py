"""Decompress a .zst file using the system libzstd (no external Python package). Usage: python3 unzst.py in.zst out"""
import ctypes, sys
L = ctypes.CDLL('libzstd.so.1')
class IB(ctypes.Structure): _fields_ = [('src', ctypes.c_void_p), ('size', ctypes.c_size_t), ('pos', ctypes.c_size_t)]
class OB(ctypes.Structure): _fields_ = [('dst', ctypes.c_void_p), ('size', ctypes.c_size_t), ('pos', ctypes.c_size_t)]
L.ZSTD_createDStream.restype = ctypes.c_void_p
L.ZSTD_decompressStream.restype = ctypes.c_size_t
L.ZSTD_decompressStream.argtypes = [ctypes.c_void_p, ctypes.POINTER(OB), ctypes.POINTER(IB)]
L.ZSTD_isError.argtypes = [ctypes.c_size_t]
L.ZSTD_initDStream.argtypes = [ctypes.c_void_p]
data = open(sys.argv[1], 'rb').read(); src = ctypes.create_string_buffer(data, len(data))
ds = L.ZSTD_createDStream(); L.ZSTD_initDStream(ds)
ib = IB(ctypes.cast(src, ctypes.c_void_p), len(data), 0); N = 1 << 20; buf = ctypes.create_string_buffer(N)
with open(sys.argv[2], 'wb') as f:
    while True:
        ob = OB(ctypes.cast(buf, ctypes.c_void_p), N, 0)
        r = L.ZSTD_decompressStream(ds, ctypes.byref(ob), ctypes.byref(ib))
        if L.ZSTD_isError(r): sys.exit('zstd error')
        f.write(buf.raw[:ob.pos])
        if ib.pos >= ib.size and ob.pos < N: break
