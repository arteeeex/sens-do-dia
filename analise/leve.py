"""Roda outro script sem atrapalhar o jogo: 1 thread, prioridade ociosa, preso a ultima thread.
Uso: python leve.py script.py args..."""
import ctypes, os, runpy, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
k32 = ctypes.WinDLL("kernel32"); k32.GetCurrentProcess.restype = ctypes.c_void_p; h = ctypes.c_void_p(k32.GetCurrentProcess())
n = os.cpu_count(); ok1 = k32.SetPriorityClass(h, 0x40); ok2 = k32.SetProcessAffinityMask(h, ctypes.c_size_t(1 << (n-1)))
if not (ok1 and ok2): sys.exit("nao consegui baixar a prioridade; nao vou rodar")
sys.argv = sys.argv[1:]; sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0]))); runpy.run_path(sys.argv[0], run_name="__main__")
