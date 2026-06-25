# Introduction to Zephyr

Zephyr is a simple version control software heavily influenced by Mercurial and Jujutsu.

## Why version control?

The question technically shouldn't be "why" because you're likely already doing it without realizing. Do you put suffixes like "_v1" or "_final" or "_finalv2" at the end of the name of the file? Do you check the "Last Modified" date when you're trying to find the correct one among the similarily-named many? All these actions are already actions of version control - managing different versions of the same thing.

## How to use it

To put files under Zephyr's management, one must first create a **repository**. Go into the directory where the files you want to manage are and run this command:

```
zephyr init
```

This would create a new sub-directory `.zephyr`; Zephyr would store necessary info under this directory.

After creating a repository, one must add (or remove) each version of the file 

```
zephyr path add [path]
zephyr path rm [path]
```

When you're ready to create a new snapshot, run this command:

```
zephyr next
```



