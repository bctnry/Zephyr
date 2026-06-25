# Zephyr objects structe

(very early draft; subject to change)

## structure

Zephyr internal stuffs are mainly stored as files under the `.zephyr/` directory.

+ DIR `.zephyr`
  + FILE `remote`
  + FILE `variants`
  + FILE `current_variant`
  + FILE `config.ini`
  + FILE `merge_status`
  + DIR `snapshot`
    + DIR (first byte of hash)
	  + DIR (second byte of hash)
	    + FILE (the rest of hash)[.ext]
  + DIR `fileset`
    + DIR (first byte of hash)
	  + DIR (second byte of hash)
	    + FILE (the rest of hash)[.ext]
  + DIR `data`

### generic structure

+ a Zephyr repository can have one or more **variants**. variants are basically branches in git.
+ a variant is simply a pointer to a **snapshot** using its **id**.
+ a **snapshot** is a point in the history which include the following things:
  + a pointer to another manifest representing a previous point in history (if there is one)
  + a pointer to a **fileset** (using its id) which describes a list of files that the repository at that point in time would have.
  + author info about who performed the manifest.
+ the **id** of a manifest/fileset is simply the SHA-256 hash value of its content.
+ a **fileset** is simply a list of file paths and a version number.
+ every path is reflected under the `data` directory in the following manner:
  + a file would have its dedicated directory, which contains the data of different version of the same file. for example, the path `src/main.c` would cause the `data` folder to have the following structure:
    ```
	+ DIR `data`
	  + DIR `src`
	    + DIR `main.c`
		  + FILE 0[.ext]
		  + FILE 1[.ext]
		  + FILE 2[.ext]
		  + FILE ...
	```
  + an empty directory would be represented by a file. for example, the path `src/empty_folder/` would be represented as:
    ```
	+ DIR `data`
	  + DIR `src`
	    + FILE `empty_folder`
	```

### format of `remote`

a list of remote. this is simply a tsv of names and URLs:

```
name1[TAB]url1
name2[TAB]url2
name3[TAB]url3
...
```

### format of `variants`

a list of variants. this is simply a tsv of names and the corresponding manifest id.

```
name1[TAB]id1
name2[TAB]id2
...
```

### format of `current_variant`

a single string (which is the name):

```
name
```

## format of snapshot files

snapshot files are tsv files (see ./tsv.md)

```
parent[TAB]parent_id_1
parent[TAB]parent_id_2
parent[TAB]parent_id_3
# ...
fileset[TAB]fileset_id
author[TAB]author_person_time
author[TAB]author_person_time
# ...
signoff[TAB]signoff_person_time
```

a "person-time" is a combination of an user identifier and a unix timestamp separated by a single space.

## format of fileset files

a fileset file contains a list of paths and their corresponding version number, one path-version in each line:

```
path1[TAB]version_number_1
path2[TAB]version_number_2
path3[TAB]version_number_3
path4[TAB]version_number_4
# ...
```

+ no matter what kind of syntax your operating system is using to represent paths, paths in a fileset files use `/` as the separator.
+ all paths are seen as relative path and resolved against the root directory of the repo, e.g. path `/some/dir/file.txt` is effectively the same as path `some/dir/file.txt`. Zephyr itself will only generate paths that does not have a starting `/`.
+ component `.` and `..` will be resolved with the meanings of "current directory" and "parent directory" respectively (e.g. path `some/dir/dir2/../file.txt` is equivalent to `some/dir/file.txt`), but `..` would stop at the root dir no matter now many you stack them (e.g. path `some/dir/../../file.txt` and `some/dir/../../../../../file.txt` are equivalent because `some/dir/../../../../..` will not resolve to a location beyond the root directory.)
+ note that since fileset files are Zephyr-style TSV files all related lexical rules also apply. e.g. if for whatever reasons your path needs to have a tab character, you can quote the entire path in double-quotes and use `\t` instead.
  + one additional escape rule: the sequence `\/`, which is not treated as an escape sequence per Zephyr-style TSV lexical rules, is converted to `/`. this is for cases where the character `/` is needed in file/folder names.
+ we don't have version numbers for empty directories. there may or may not be a version number for a path representing an empty directory, and if there do be one, the version number is ignored.

## format of the config




