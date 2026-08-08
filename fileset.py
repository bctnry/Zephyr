import os
import pathlib
import hashlib
from tsv import ParseTSV

class Fileset:
    def __init__(self, repo, obj_id):
        self.repo = repo
        first_byte = obj_id[:2]
        second_byte = obj_id[2:4]
        rest_byte = obj_id[4:]
        self.path = repo.zephyr_dir / "fileset" / first_byte / second_byte / rest_byte
        self.obj_id = obj_id
        with open(self.path, 'r') as f:
            s = f.read()
        t = ParseTSV(s)
        authors = []
        signoffs = []
        parents = []
        message = ''
        filelist = {}
        for k, v in t:
            if k == 'author':
                authors.append(v)
            elif k == 'signoff':
                signoffs.append(v)
            elif k == 'message':
                message = v
            elif k == 'parent':
                parents.append(v)
            else:
                filelist[k] = v
        self.author_list = authors
        self.signoff_list = signoffs
        self.parent_list = parents
        self.message = message
        self.filelist = filelist

    def __str__(self):
        content = []
        for k in self.author_list:
            content.append(f'author\t{k}')
        for k in self.signoff_list:
            content.append(f'signoff\t{k}')
        content.append(f'message\t{self.message}')
        for k in self.parent_list:
            content.append(f'parent\t{k}')
        for k in self.filelist:
            version = self.filelist[k]
            content.append(f'{k}\t{version}')
        content.append('')
        return '\n'.join(content)
        
    def recalculate_id(self):
        content = str(self)
        m = hashlib.sha256()
        m.update(content.encode('utf-8'))
        digest = m.hexdigest()
        self.obj_id = digest
        return digest

    def recalculate_id_and_save(self):
        content = str(self)
        digest = self.recalculate_id()
        first_byte = digest[:2]
        second_byte = digest[2:4]
        rest_byte = digest[4:]
        fileset_path = self.repo.zephyr_dir / "fileset" / first_byte / second_byte / rest_byte
        os.makedirs(fileset_path.parent, exist_ok=True)
        with open(fileset_path, 'w') as f:
            f.write(content)
        return digest

