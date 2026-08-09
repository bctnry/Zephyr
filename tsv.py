from auxfuncs import is_hex_digit, hex2num, parse_escape, escape

def ParseTSV(s):
    res = [[parse_escape(k) for k in i.split('\t')]
           for i in s.split('\n')
           if i.strip() and not i.startswith('#')]
    return res

class TSVDict:
    """
    Class for the TSV files that only contains two columns: key and value.
    """
    def __init__(self, p):
        self.path = p
        with open(p, 'r') as f:
            s = f.read()
        ss = ParseTSV(s)
        self.content = {r[0]:r[1] for r in ss}

    def sync(self):
        with open(self.path, 'r') as f:
            s = f.read()
        ss = ParseTSV(s)
        self.content = {r[0]:r[1] for r in ss}

    def update(self):
        with open(self.path, 'w') as f:
            for k in self.content:
                f.write(f'{k}\t{escape(self.content[k])}\n')

    def contain(self, k):
        return self.content.get(k)

    def set(self, k, v):
        self.content[k] = v

    def delete(self, k):
        del self.content[k]

    def get(self, k):
        return self.content[k]

    def records(self):
        return self.content

    def clean(self):
        self.content = {}
    
