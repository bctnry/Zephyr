# quickstart for git users

```
zephyr init [location?]
git init
# there's no 
```


zephyr next  -- solidify the current edit

    solidify the current edit 

    if there's no change registered at all, this command would be a no-op.


```
zephyr variant  -- list all known variants

```

```
zephyr variant switch  -- 
git checkout {name}
```

zephyr history  -- display log
zephyr history traverse  -- traverse across 

zephyr clone [url|name]  -- clone from url/remote
zephyr push [url|name|] [variant-name?]  -- push to remote
zephyr pull [url|name|] [variant-name?]  -- pull from remote

zephyr remote  -- list all remote
zephyr new remote [name] --url=[url]  -- new remote
zephyr delete remote [name]

zephyr merge --provider=[variant] --receiver=[variant] 
  
    Place the files of the provider variant on top of the receiver variant.
	
zephyr merge complete
zephyr merge discard

zephyr resolve [path] --version=[provider|receiver|current]

    Decide which version should

