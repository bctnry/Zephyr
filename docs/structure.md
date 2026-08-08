# Zephyr repository structure v0

(very early draft; subject to change)

## structure

Zephyr internal stuffs are mainly stored as files under the `.zephyr/` directory.

+ DIR `.zephyr`
  + FILE `variant_list`
  + FILE `current_variant`
  + FILE `config.ini`
  + DIR `fileset`
    + DIR `[first byte of hash in hex]`
	  + DIR `[second byte of hash in hex]`
	    + FILE `[rest of the hash]`
  + DIR `archive`
    + (see below)
  + DIR `staging`
    + DIR `data`
	+ FILE `filelist`

### generic structure

+ a Zephyr repository holds onto different versions of files solely by having exact copies of them.
  + these copies are stored under the `.zephyr/archive` folder.
  + in structure v0, no historical versions of files are compressed.
  + every path is reflected under the `.zephyr/archive` directory in the following manner:
    + a file would have its dedicated directory, which contains the data of different version of the same file.
	  + for example, the path `src/main.c` would cause the `data` folder to have the following structure:
        ```
          + DIR `archive`
            + DIR `src`
    	      + DIR `main.c`
		  	    + FILE `latest`
    	  	    + FILE 0
    	  	    + FILE 1
    	  	    + FILE 2
    	  	    + FILE ...
        ```
	    + the file `latest` contains a single number noting the "latest version" of the file.
		  + assume its content is the number `{n}`; when Zephyr tries to archive a new version of `src/main.c` it will:
	        + copy the file to `.zephyr/archive/src/main.c/{n}`
	        + replacing the content of `.zephyr/archive/src/main.c/latest` from `{n}` to `{n+1}`
+ a Zephyr repository also has a "staging area" under the folder `staging`.
  + under the `staging` folder there's a `data` folder and a `filelist` file.
  + unlike `archive`, the structure under `.zephyr/staging/data` is exactly the same as the working area.
  + the file `.zephyr/staging/filelist` is a TSV file with paths and the hashes of their corresponding file content.
    + a file staged to be *deleted* has the hash part set to an empty string.
  + for example, when the user registers the file `src/main.c`, Zephyr will:
    + create folder `.zephyr/staging/data/src` if not created;
	+ copy the file `src/main.c` to `.zephyr/staging/data/src/main.c`
	+ calculate the hash (SHA256) of the file `src/main.c` as `H`
	+ add the record `src/main.c {H}` to the file `.zephyr/staging/filelist`
  + files under the staging folder is copied to the `archive` folder upon committing.
+ a Zephyr repository calls a point in the history of the whole repository as a `fileset`.
  + `fileset` are files containing a fileset's metadata and its list of filepaths & versions (see below "format of fileset files")
  + its **id** is the hash (SHA256) of its whole content.
  + 
+ a Zephyr repository can have one or more **variants**.
  + variants are pointers into filesets.
  + variants are stored under the file `.zephyr/variant_list`. (see below "format of `variant_list`")
  + the name of the "current variant" is stored under the file `.zephyr/current_variant`.
    + it's simply a name that *must* appear in `.zephyr/variant_list`.
	+ new commit would be made using the fileset the variant reference points to as its parent.

### format of `variant_list`

a list of variants. this is simply a tsv of names and the corresponding manifest id.

```
name1[TAB]id1
name2[TAB]id2
...
```

### format of fileset files

fileset files are tsv files (see ./tsv.md)

```
author[TAB]author_person_time
author[TAB]author_person_time
# ...
signoff[TAB]signoff_person_time
# ...
message[TAB]message_text
parent[TAB]parent_id_1
parent[TAB]parent_id_2
parent[TAB]parent_id_3
# ...
path1[TAB]version_number_1
path2[TAB]version_number_2
path3[TAB]version_number_3
path4[TAB]version_number_4
```

+ a "person-time" is a combination of an user identifier and a unix timestamp separated by a single space.
+ no matter what kind of syntax your operating system is using to represent paths, paths in a fileset files use `/` as the separator.
+ all paths are seen as relative path and resolved against the root directory of the repo, e.g. path `/some/dir/file.txt` is effectively the same as path `some/dir/file.txt`. Zephyr itself will only generate paths that does not have a starting `/`.
+ component `.` and `..` will be resolved with the meanings of "current directory" and "parent directory" respectively (e.g. path `some/dir/dir2/../file.txt` is equivalent to `some/dir/file.txt`), but `..` would stop at the root dir no matter now many you stack them (e.g. path `some/dir/../../file.txt` and `some/dir/../../../../../file.txt` are equivalent because `some/dir/../../../../..` will not resolve to a location beyond the root directory.)
+ note that since fileset files are Zephyr-style TSV files all related lexical rules also apply. e.g. if for whatever reasons your path needs to have a tab character, you can quote the entire path in double-quotes and use `\t` instead.
  + one additional escape rule: the sequence `\/`, which is not treated as an escape sequence per Zephyr-style TSV lexical rules, is converted to `/`. this is for cases where the character `/` is needed in file/folder names.
+ we don't have version numbers for empty directories. there may or may not be a version number for a path representing an empty directory, and if there do be one, the version number is ignored.

## format of `config.ini`

an INI file (see `ini.md`)
currently supports these fields:

+ group `general`
  + key `author`: used when creating new commit.
  + key `format_ver`: `0`


