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
author          {author_1_person_time}
author          {author_2_person_time}
# ...
signoff         {signoff_1_person_time}
# ...
message         {message_text}
parent          {parent_id_1}
parent          {parent_id_2}
parent          {parent_id_3}
# ...
{path1}         {local_filever_1}    {filever_1}    {filever_2}      ...
{path2}         {local_filever_1}    {filever_1}    {filever_2}      ...
{path3}         {local_filever_1}    {filever_1}    {filever_2}      ...
{path4}         {local_filever_1}    {filever_1}    {filever_2}      ...
```

+ a "person-time" is a combination of an user identifier and a unix timestamp separated by a single space.
+ for file paths:
  + no matter what kind of syntax your operating system is using to represent paths, paths in a fileset files use `/` as the separator.
  + all paths are seen as relative path and resolved against the root directory of the repo.
    + there shouldn't be any preceding slash, e.g. path `some/dir/file.txt` is valid but `/some/dir/file.txt` is wrong.
	+ there shouldn't be any `.` (which refers to the "current directory") and `..` (which refers to the "parent directory").
+ fileset files are Zephyr-style TSV files; all related lexical rules also apply.
  + e.g. if for whatever reasons your path needs to have a tab character, you can quote the entire path in double-quotes and use `\t` instead.
  + one additional escape rule: the sequence `\/`, which is not treated as an escape sequence per Zephyr-style TSV lexical rules, is converted to `/`. this is for cases where the character `/` is needed in file/folder names.
+ Zephyr, like Mercurial, doesn't support representing empty directories.
+ each path is followed by an integer (version number, referring to the local archive) and a list of zero-or-more "file-ver".
  + a "file-ver" is for describing the sources that formed this specific version of the file.
    + it's a combination of three things: source path (optional), source author (optional), and an integer representing the version number.
    + the full textual format for a file-ver is `{source_path}:{source_author}_{ver}`.
      + if source path is omitted, then the source path is assumed to be the same, and the colon `:` is optioinal.
	  + if source author is omitted, then the source author is assumed to be the local author, and the underscore `_` is optional.
	+ the source path part is used in case of renamings.
	  + e.g. if one renames `a.txt` (which has 5 versions beforehand) to `a.old.txt` (which has 3), Zephyr would save this record:
	    ```
		a.old.txt      4      a.txt:5
		```
	    this means "the content of the path `a.old.txt` version 4 is from the content of the path `a.txt` version 5.
	+ the source author part is used in case of merging. (see [./merge.md](./merge.md) for more info)
	  + e.g. if one merges from author `bob` the path `a.txt` (which has 4 versions locally and 5 versions from `bob`), Zephyr would save this record:
	  ```
	  a.txt    5    bob_5
	  ```
	    of course one could write `a.txt:bob_5`, which is equivalent.

## format of `config.ini`

an INI file (see `ini.md`)
currently supports these fields:

+ group `general`
  + key `author`: used when creating new commit.
  + key `format_ver`: `0`


