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
    
def is_hex_digit(s):
    return (
        ('0' <= s <= '9')
        or ('a' <= s <= 'f')
        or ('A' <= s <= 'F')
    )

def hex2num(s):
    if '0' <= s <= '9': return ord(s)-ord('0')
    elif 'a' <= s <= 'f': return ord(s)-ord('a')+10
    elif 'A' <= s <= 'F': return ord(s)-ord('A')+10
    
def parse_escape(x):
    xlen = len(x)
    use_escape = False
    if xlen > 0 and x[0] == '"':
        use_escape = True
        x = x[1:-1]
        xlen -= 2
    if not use_escape:
        return x
    i = 0
    res = []
    while i < xlen:
        if x[i] == '\\':
            if i+1 < xlen:
                if x[i+1] == 't':
                    res.append('\t')
                    i += 2
                elif x[i+1] == 'r':
                    res.append('\r')
                    i += 2
                elif x[i+1] == 'n':
                    res.append('\n')
                    i += 2
                elif x[i+1] == 'b':
                    res.append('\b')
                    i += 2
                elif x[i+1] == '"':
                    res.append('"')
                    i += 2
                elif x[i+1] == 'x':
                    if i+3 < xlen:
                        digit1 = x[i+2]
                        digit2 = x[i+3]
                        res.append(chr(hex2num(digit1)*16+hex2num(digit2)))
                        i += 4
                elif x[i+1] == 'u':
                    j = i+2
                    nres = 0
                    while j < xlen and is_hex_digit(x[j]):
                        nres *= 16
                        nres += hex2num(x[j])
                        j += 1
                    res.append(chr(nres))
                    i = j
                else:
                    res.append(x[i])
                    i += 1
            else:
                res.append(x[i])
                i += 1
        else:
            res.append(x[i])
            i += 1
    return ''.join(res)

def escape(x):
    need_quote = False
    res = []
    for i in x:
        if i == '\t':
            need_quote = True
            res.append('\\t')
        elif i == '\r':
            need_quote = True
            res.append('\\r')
        elif i == '\n':
            need_quote = True
            res.append('\\n')
        elif i == '\b':
            need_quote = True
            res.append('\\b')
        else:
            res.append(i)
    k = ''.join(res)
    return k if not need_quote else f'"{k}"'

