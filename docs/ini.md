# ini files

the INI file format used by Zephyr is described as follows

+ an INI file is made up of one or many sections which may or may not contain a "section header".
  + there can only be one section in a single INI file that's without a section header and it must be at the top of the file.
+ if a line starts with `#` (with no whitespace before it), it is parsed as comment lines that does not contain content.
+ section headers are of the format `^\[[a-zA-Z0-9_-/]+\]\s+$`
  + while the textual format of the INI file is flat and without a structure, Zephyr express "subsections" by having section names containing slashes `/`.
    + e.g. `[src/main/example]` is considered a subsection of the section `[src/main]`, which is in turn a subsection of `[src]`.
    + the order of the sections in the files does not matter.
+ all the lines after one section header up till the next is considered to be the key-value contents of under that section
+ key-value pairs are of the format `^\s*[a-zA-Z0-9_-]+(?:\s*=\s*.*\s*)?$`
  + in plain language:
    + keys must be a combination of and only of lowercase/uppercase letters, or digits, or underscore, or hyphen.
	+ if there is a value, it must be separated from the key by an equal sign `=`.
	+ whitespaces around the key and the equal sign is ignored.
	+ the "value" part is optional. for any key `k`, if there *isn't* a value part, it's equivalent to writing `k=k`.
	  + e.g. having `some_config` under `[some_section]` is equivalent to having `some_config=some_config` under `[some_section]`.
	+ the part after the equal sign is to be parsed like values in TSV files
	  + with the whitespaces surrounding it ignored, so e.g. if you want to make the key `some_key` has the value `"   some preceding space"`, you must write `some_key="   some preceding space"` instead of just `some_key=   some preceding space`.
	  

