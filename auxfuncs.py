import os

def FileEqual(f1, f2):
    f1size = os.fstat(f1.fileno()).st_size
    f2size = os.fstat(f2.fileno()).st_size
    if f1size != f2size:
        print('hello???')
        return False
    while True:
        f1r = f1.read(1)
        f2r = f2.read(1)
        if f1r != f2r: return False
        if not f1r or not f2r: break
    return True
    
