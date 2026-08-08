import os
import shutil
import pathlib
import datetime
import hashlib
from tsv import ParseTSV, TSVDict
from ini import INI
from fileset import Fileset
from auxfuncs import FileEqual

class ZephyrRepository:
    def __init__(self, p: str):
        self.root = pathlib.Path(p)
        zephyr_dir = self.zephyr_dir = self.root / ".zephyr"
        self.__variant_list_path = zephyr_dir / "variant_list"
        self.__current_variant_path = zephyr_dir / "current_variant"
        self.__config_ini_path = zephyr_dir / "config.ini"
        self.__fileset_path = zephyr_dir / "fileset"
        self.__archive_path = zephyr_dir / "archive"
        self.__staging_path = zephyr_dir / "staging"
        self.__staging_data_path = zephyr_dir / "staging" / "data"
        self.__staging_filelist_path = zephyr_dir / "staging" / "filelist"
        if ZephyrRepository.is_zephyr_repo(self.root):
            self.__variant_list = TSVDict(self.__variant_list_path)
            self.__staging_filelist = TSVDict(self.__staging_filelist_path)
            self.__config = INI(self.__config_ini_path)

    def __load_config(self):
        if not self.__config_ini_path.exists():
            raise Exception(f'config.ini not exists. not a zephyr repo?')
        self.__config = INI(self.__config_ini_path)
        
    def init(self):
        if ZephyrRepository.is_zephyr_repo(self.root):
            raise Exception(f'already a zephyr repo.')
        zephyr_dir = self.zephyr_dir
        variant_list_path = self.__variant_list_path
        current_variant_path = self.__current_variant_path
        config_ini_path = self.__config_ini_path
        fileset_path = self.__fileset_path
        archive_path = self.__archive_path
        staging_path = self.__staging_path
        if not zephyr_dir.exists():
            os.mkdir(zephyr_dir)
        if not variant_list_path.exists():
            with open(variant_list_path, 'w') as f:
                f.write(f'master\t{"0"*64}')
        if not current_variant_path.exists():
            with open(current_variant_path, 'w') as f:
                f.write('master')
        if not config_ini_path.exists():
            with open(config_ini_path, 'w') as f:
                f.write('''[general]
author=zephyr_user
format_ver=0
''')
        if not fileset_path.exists():
            os.mkdir(fileset_path)
        if not archive_path.exists():
            os.mkdir(archive_path)
        if not staging_path.exists():
            os.mkdir(staging_path)
        if not self.__staging_data_path.exists():
            os.mkdir(self.__staging_data_path)
        if not self.__staging_filelist_path.exists():
            with open(self.__staging_filelist_path, 'w') as f:
                f.write('')
        self.__load_config()

    def __get_latest_fileset_id(self):
        self.__variant_list.sync()
        self.__current_variant_sync()
        return self.__variant_list.get(self.__current_variant)
        
    def stage(self, p):
        rel_p = self.__resolve_path(p)
        abs_p = (self.root / rel_p).absolute()
        if not rel_p.exists():
            # stage for deletion
            fs_id = self.__get_latest_fileset_id()
            if set(fs_id) == set('0'):
                raise Exception(f'file {p} not found in working area')
            fs = Fileset(self, fs_id)
            if str(rel_p) not in fs.filelist:
                raise Exception(f'file {p} not found in working area')
            self.__staging_filelist.set(rel_p, '')
            self.__staging_filelist.update()
            return
        
        fs_id = self.__get_latest_fileset_id()
        if set(fs_id) != set('0'):
            fs = Fileset(self, fs_id)
            if str(rel_p) in fs.filelist:
                version = fs.filelist[str(rel_p)]
                p = self.__get_version_from_archive(rel_p, version)
                with open(abs_p, 'r') as a:
                    with open(p, 'r') as b:
                        verdict = FileEqual(a, b)
                if verdict:
                    raise Exception(f'no change for file {p}')

        target_abs = (self.__staging_data_path / rel_p).absolute()
        os.makedirs(target_abs.parent, exist_ok=True)
        shutil.copy2(abs_p, target_abs)
        # hash the content of the file here.
        with open(abs_p, 'rb') as f:
            hash = hashlib.file_digest(f, 'sha256')
        self.__staging_filelist.set(rel_p, hash.hexdigest())
        self.__staging_filelist.update()
        
    def unstage(self, p):
        rel_p = self.__resolve_path(p)
        target_abs = (self.__staging_data_path / rel_p).absolute()
        if not target_abs.exists():
            raise Exception(f'file {p} not staged')
        os.remove(target_abs)
        self.__staging_filelist.delete(str(rel_p))
        self.__staging_filelist.update()

    def __resolve_path(self, p):
        real_p = self.root / pathlib.Path(p)
        real_p = real_p.expanduser().absolute()
        try:
            real_p = real_p.resolve()
        except:
            raise Exception('failed to resolve path. symlink encountered?')
        try:
            rel = real_p.relative_to(self.root)
        except:
            raise Exception(f'path {real_p} is not a subpath of {self.root}')
        return rel

    def __add_new_version_from_staging(self, p, from_staging=True):
        rel_p = self.__resolve_path(p)
        archive_dir_p = self.__archive_path / rel_p
        if not archive_dir_p.exists():
            os.makedirs(archive_dir_p, exist_ok=True)
            with open(archive_dir_p / 'latest', 'w') as f:
                f.write('0')
                latest_ver = None
        else:
            with open(archive_dir_p / 'latest', 'r') as f:
                latest_ver = int(f.read())
        target_ver = 0 if latest_ver is None else latest_ver + 1
        target_p = archive_dir_p / str(target_ver)
        if from_staging:
            source_p = self.__staging_data_path / rel_p
            if not source_p.exists():
                raise Exception(f'file {p} not staged')
        else:
            source_p = self.root / rel_p   
        shutil.move(source_p, target_p)
        with open(archive_dir_p / 'latest', 'w') as f:
            f.write(str(target_ver))
        return target_ver

    def __get_version_from_archive(self, p, ver):
        """
        this function returns a path instead of a file handle.
        """
        rel_p = self.__resolve_path(p)
        archive_dir_p = self.__archive_path / rel_p
        archive_p = archive_dir_p / str(ver)
        return archive_p
    
    def __get_latest_version_from_archive(self, p):
        """
        this function returns a path instead of a file handle.
        """
        rel_p = self.__resolve_path(p)
        archive_dir_p = self.__archive_path / rel_p
        archive_latest_p = archive_dir_p / "latest"
        with open(archive_latest_p, 'r') as f:
            s = int(f.read())
        return self.__get_version_from_archive(p, s)
    
    def commit(self, message=''):
        self.__current_variant_sync()
        self.__variant_list.sync()
        parent_id = self.__variant_list.get(self.__current_variant)
        filelist = {}
        if set(parent_id) != set('0'):   # no parent; first commit
            fs = Fileset(self, parent_id)
            filelist = fs.filelist
        content = []
        t = int(datetime.datetime.now().timestamp())
        author = self.__config.get('general', 'author')
        signoff = author
        content.extend([
            f'author\t{author} {t}',
            f'signoff\t{author} {t}',
            f'message\t{message}',
        ])
        content.append(f'parent\t{parent_id}')
        self.__staging_filelist.sync()
        # TODO: make a transaction so that it can be undo-ed cleanly
        sfr = self.__staging_filelist.records()
        for k in sfr:
            if not sfr[k]:
                if k in sfr:
                    del filelist[k]
            else:
                version = self.__add_new_version_from_staging(k)
                filelist[k] = version
        for k in filelist:
            content.append(f'{k}\t{filelist[k]}')
        content.append('')
        commit_obj = '\n'.join(content)
        m = hashlib.sha256()
        m.update(commit_obj.encode('utf-8'))
        digest = m.hexdigest()
        first_byte = digest[:2]
        second_byte = digest[2:4]
        rest_byte = digest[4:]
        fileset_path = self.__fileset_path / first_byte / second_byte / rest_byte
        os.makedirs(fileset_path.parent, exist_ok=True)
        with open(fileset_path, 'w') as f:
            f.write(commit_obj)
        self.__variant_list.set(self.__current_variant, digest)
        self.__variant_list.update()
        self.__staging_filelist.clean()
        self.__staging_filelist.update()
        return digest
        
    def amend(self, message=''):
        content = []
        self.__current_variant_sync()
        self.__variant_list.sync()
        fs_id = self.__variant_list.get(self.__current_variant)
        fs = Fileset(self, fs_id)
        t = int(datetime.datetime.now().timestamp())
        author = self.__config.get('general', 'author')
        author_time = f'{author} {t}'
        fs.author_list = [author_time]
        fs.signoff_list = [author_time]
        if message:
            fs.message = message
        # TODO: make a transaction so that it can be undo-ed cleanly
        self.__staging_filelist.sync()
        sfr = self.__staging_filelist.records()
        for k in sfr:
            if not sfr[k]:
                if k in fs.filelist:
                    del fs.filelist[k]
            else:
                version = self.__add_new_version_from_staging(k)
                fs.filelist[k] = version
        new_id = fs.recalculate_id_and_save()
        self.__variant_list.set(self.__current_variant, new_id)
        self.__variant_list.update()
        self.__staging_filelist.clean()
        self.__staging_filelist.update()
        return new_id

    def __current_variant_sync(self):
        with open(self.__current_variant_path, 'r') as f:
            current_variant = f.read()
        self.__current_variant = current_variant
        
    def __current_variant_update(self):
        with open(self.__current_variant_path, 'r') as f:
            f.write(self.__current_variant)
        
    def variant_new(self, name):
        if not ZephyrRepository.is_zephyr_repo(self.root):
            raise Exception('not a zephyr repo')
        self.__variant_list.sync()
        self.__current_variant_sync()
        if self.__variant_list.contain(name) is not None:
            raise Exception(f'variant `{name}` already exists')
        if self.__variant_list.contain(self.__current_variant) is None:
            raise Exception(f'current variant `{self.__current_variant}` does not exists... corrupted repo?')
        hash = self.__variant_list.get(self.__current_variant)
        self.__variant_list.set(name, hash)
        self.__variant_list.update()

    def variant_delete(self, name):
        if not ZephyrRepository.is_zephyr_repo(self.root):
            raise Exception('not a zephyr repo')
        self.__variant_list.sync()
        self.__current_variant_sync()
        if not self.__variant_list.contain(name):
            raise Exception(f'variant `{name}` already does not exists')
        if name == self.__current_variant:
            raise Exception(f'cannot remove currently active variant; please move onto other variants first using `zephyr goto`.')
        self.__variant_list.delete(name)
        self.__variant_list.update()

    def variant_list(self):
        if not ZephyrRepository.is_zephyr_repo(self.root):
            raise Exception('not a zephyr repo')
        self.__variant_list.sync()
        return self.__variant_list.records()

    def config(self, group, key, value=None):
        if value is None:
            return self.__config.get(group, key)
        else:
            self.__config.set(group, key, value)
            self.__config.update()

    def current_variant(self):
        self.__current_variant_sync()
        return self.__current_variant

    def staging_filelist(self):
        return self.__staging_filelist.records()
    
    @staticmethod
    def is_zephyr_repo(p):
        root = pathlib.Path(p)
        zephyr_dir = root / ".zephyr"
        variant_list_path = zephyr_dir / "variant_list"
        current_variant_path = zephyr_dir / "current_variant"
        config_ini_path = zephyr_dir / "config.ini"
        fileset_path = zephyr_dir / "fileset"
        archive_path = zephyr_dir / "archive"
        staging_path = zephyr_dir / "staging"
        return (
            root.exists()
            and (zephyr_dir.exists() and zephyr_dir.is_dir())
            and (variant_list_path.exists() and variant_list_path.is_file())
            and (current_variant_path.exists() and current_variant_path.is_file())
            and (config_ini_path.exists() and config_ini_path.is_file())
            and (fileset_path.exists() and fileset_path.is_dir())
            and (archive_path.exists() and archive_path.is_dir())
            and (staging_path.exists() and staging_path.is_dir())
        )
