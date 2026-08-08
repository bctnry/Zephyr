import configparser

# ini parser.
# TODO: replace this with a proper one instead of stealing from built-in.

class INI:
    def __init__(self, p):
        self.path = p
        self.config = configparser.ConfigParser()
        with open(p, 'r') as f:
            s = f.read()
        self.config.read_string(s)

    def sync(self):
        with open(self.path, 'r') as f:
            s = f.read()
        self.config.read_string(s)

    def update(self):
        with open(self.path, 'w') as f:
            self.config.write(f)

    def set(self, section, key, value):
        self.config.set(section, key, value)

    def get(self, section, key, fallback=None):
        return self.config.get(section, key, fallback=fallback)
        
