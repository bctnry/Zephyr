# merging in Zephyr

(very early draft; subject to change)

merging involves unpacking other people's packed repo into your local repo. a packed repo would contain the `config.ini`, which in turns contains the author id. this author id would be used as a prefix to many of the loaded foreign artifacts.

assuming you're `alice` and the incoming pack is of author `bob`. bob has a fork of the repo containing fs id `id_1` which refers to the version 2 of path `path_1` and the version 3 of path `path_2`. now that this version 2 and 3 are on bob's machine, not alice's; when packing the repo, bob's machine should and would include the version 2 of `path_1` and version 3 of `path_2` in the pack. this included versions of `path_1` and `path_2` would be loaded into `.zephyr/archive/{path_1}/bob_2` and `.zephyr/archive/{path_2}/bob_3` (instead of just `.zephyr/archive/{path_1}/2` and `.zephyr/archive/{path_2}/3` which is without the `bob` prefix and is wrong, since these paths are for local versions).

fileset files work similarily - for any fs id `i`, the fileset file would be stored at `.zephyr/fileset/{first_byte}/{second_byte}/bob_{rest_of_the_hash}`. in the merged fileset file it should be written like this:

```
author ...
# ...
parent         {local id}
parent         bob_{bob's incoming id}
# ...
{path_1}       {local id}         bob_2
{path_2}       {local id}         bob_3
```

note that despite it being stored in `{first_byte}/{second_byte}/bob_{rest}`, it's still referred as `bob_{first_byte}{second_byte}{rest}` in the fileset file representing the merge.

if it's decided to directly use bob's version of some file (e.g. `{path_1}`), Zephyr would create a new version with the same content. for example, assume the latest local version of `{path_1}` is 11 and the latest local version of `{path_1}` in bob's machine is 4, bob's version would be stored as `bob_4`, but at the same time of the merge Zephyr would copy that version and create the local version 12:

```
{path_1}       12       bob_4
```

Zephyr, by requiring the one who merges to manually confirm everything, supports artibrary-way merge. a 4-way merge, for example, could have a fileset that's like this:

```
author           author_1 10000010
author           author_2 10000002
author           author_3 10000003
author           author_4 10000004
# ...
signoff          author_1 10000111
parent           {local id}
parent           author_2_{local id}
parent           author_3_{local id}
parent           author_4_{local id}
# ...
{path_1}         {local_id}       author_2_{a2id1}       author_3_{a3id1}       author_2_{a4id1}
{path_2}         {local_id}       author_2_{a2id2}       author_2_{a4id2}
{path_1}         {local_id}       author_3_{a3id3}
# ...
```

