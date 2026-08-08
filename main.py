import os
import sys
import shutil
import pathlib
import hashlib
import datetime
from tsv import ParseTSV, TSVDict
from ini import INI
from repo import ZephyrRepository
from fileset import Fileset

HELP = {
    'zephyr': '''
zephyr - version control for the rest of us
  common commands:  (zephyr [command])
    init  --  initialize a zephyr repository at the current working directory
    stage {path}  --  copy a file to the staging area
    unstage {path}  --  remove a file from the staging area
    commit  --  create a new commit using the currently staged files
    amend  --  change the latest committed fileset with the staging area
    variant new {name}  --  create a new variant from the current head
    variant delete  {name}  --  delete the branch reference
    variant list  --  list all variants
    config {group} {key} {value?}  --  get/set config
    history {variant?}  --  show history
'''.strip() + '\n',
    'zephyr variant': '''
'''.strip() + '\n',
    'zephyr variant new': '''
'''.strip() + '\n',
    'zephyr variant delete': '''
'''.strip() + '\n',
    'zephyr variant list': '''
'''.strip() + '\n',
    'zephyr status': '''
'''.strip() + '\n',
    'zephyr config': '''
'''.strip() + '\n',
}

if len(sys.argv) <= 1:
    print(HELP['zephyr'])
    sys.exit(0)

root_dir = os.getcwd()
repo = ZephyrRepository(root_dir)

cmd_large = sys.argv[1]
if cmd_large == 'init':
    repo.init()
elif cmd_large == 'stage':
    if len(sys.argv) <= 2:
        print(HELP['zephyr stage'])
        sys.exit(0)
    p = sys.argv[2]
    repo.stage(p)
elif cmd_large == 'unstage':
    if len(sys.argv) <= 2:
        print(HELP['zephyr unstage'])
        sys.exit(0)
    p = sys.argv[2]
    repo.unstage(p)
elif cmd_large == 'commit':
    msg = ''
    # zephyr commit msg
    if len(sys.argv) >= 3:
        msg = sys.argv[2]
    print(repo.commit(message=msg))
elif cmd_large == 'amend':
    msg = ''
    # zephyr amend msg
    if len(sys.argv) >= 3:
        msg = sys.argv[2]
    print(repo.amend(message=msg))
elif cmd_large == 'variant':
    if len(sys.argv) <= 2:
        print(HELP['zephyr variant'])
        sys.exit(0)
    cmd_variant = sys.argv[2]
    if cmd_variant == 'new':
        if len(sys.argv) <= 3:
            print(HELP['zephyr variant new'])
            sys.exit(0)
        # TODO: check if name is valid
        name = sys.argv[3]
        repo.variant_new(name)
    elif cmd_variant == 'delete':
        if len(sys.argv) <= 3:
            print(HELP['zephyr variant delete'])
            sys.exit(0)
        # TODO: check if name is valid
        name = sys.argv[3]
        repo.variant_delete(name)
    elif cmd_variant == 'list':
        r = repo.variant_list()
        for k in r:
            print(f'{k}\t{r[k]}')
    else:
         raise Exception(f'unsupported command: variant {cmd_variant}')
elif cmd_large == 'config':
    if len(sys.argv) <= 2:   # zephyr config
        print(HELP['zephyr config'])
        sys.exit(0)
    if len(sys.argv) <= 3:   # zephyr config {group}
        print(HELP['zephyr config'])
        sys.exit(0)
    group = sys.argv[2]
    key = sys.argv[3]
    value = None if len(sys.argv) <= 4 else sys.argv[4]
    if value is None:
        k = repo.config(group, key)
        if k is None:
            sys.exit(1)
        print(k)
    else:
        repo.config(group, key, value)
elif cmd_large == 'history':
    current_variant = repo.current_variant()
    variant_list = repo.variant_list()
    if not variant_list.get(current_variant):
        raise Exception(f'current variant {current_variant} not exist; corrupt state?')
    fs_id = variant_list.get(current_variant)
    while set(fs_id) != set('0'):
        fs = Fileset(repo, fs_id)
        author_list = fs.author_list
        message = fs.message
        name, t = author_list[0].split(' ')
        print(f'{t}\t{name}\t{fs_id}')
        print(f'\t{message}')
        parent_list = fs.parent_list
        fs_id = parent_list[0]
        
elif cmd_large == 'status':
    # TODO: change this to something similar to `git status`.
    cv = repo.current_variant()
    vl = repo.variant_list().get(cv)
    print(f'{cv}\t{vl}\n')
    print('# staged')
    for k in repo.staging_filelist():
        print(f'{k}')
else:
    raise Exception(f'unknown command: {sys.argv[1]}')

