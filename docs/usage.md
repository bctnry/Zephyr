zephyr init  --  initialize a zephyr repository at the current working directory
zephyr stage {path}  --  add a file or declare the deletion of a file to the staging area
zephyr unstage {path}  --  remove a file or a declaration of deleteion from the staging area
zephyr commit {msg?}  --  create a new fileset
zephyr amend {msg?} --  change the latest committed fileset with the staging area
zephyr status  --  show current status
zephyr variant new {name}  --  create a new variant from the current head
zephyr variant [del|delete]  {name}  --  delete the branch reference
zephyr variant list  --  list all variants
zephyr config {group} {key} {value?}  --  get/set config
zephyr history {variant?}  --  show history

(not implemented for now:)
zephyr goto {variant}  --  switch to a variant
zephyr get {zpath} {target}  --  retrieve a file via the zpath
zephyr pack latest {packfile?}  --  pack the current repository (staging area included)
zephyr pack all {packfile?}  --  pack the current repository (working tree included)
zephyr unpack {packfile} {target}

