zephyr init  --  initialize a zephyr repository at the current working directory

zephyr stage {path}  --  copy a file to the staging area
zephyr unstage {path}  --  remove a file from the staging area
zephyr commit  --  draft a fileset
zephyr amend  --  change the latest committed fileset with the staging area

zephyr variant new {name}  --  create a new variant from the current head
zephyr variant [del|delete]  {name}  --  delete the branch reference
zephyr variant list  --  list all variants

zephyr history {variant?} --  show history

zephyr get {zpath} {target}  --  retrieve a file via the zpath

zephyr goto {zpath}  --  

zephyr pack latest {packfile?}  --  pack the current repository (staging area included)
zephyr pack all {packfile?}  --  pack the current repository (working tree included)
zephyr unpack {packfile} {target}

