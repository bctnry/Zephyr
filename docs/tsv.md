# tab-separated values

Zephyr uses **tab-separated values** for many of its metadata files.

+ all values are strings. there is no numbers or anything.
+ despite places in the documentation uses lines that starts w/ `#` as comment lines, the tsv format Zephyr expects actually **does not support comment lines**.
+ values are separated by the tab character.
+ values can be quoted in double-quotes. within a quoted string the following escape sequence applies:
  + `\t` - tab.
  + `\r` - carriage return.
  + `\n` - new line.
  + `\b` - backspace.
  + `\xNN` - any 1-byte character.
  + `\uNNNN` - any unicode character (codepoint in hexadecimal)
    + doesn't have to be 4 digits. e.g. `\u8` and `\u08` and `\u0008` and `\x08` are all equivalent.
  + `\"` - double quote.
  + any other characters prefixed with `\` are not escaped; both the `\` and the character after it are retained. e.g. `"\v"` is not an escape sequence despite some other languages use it to represent the vertical tab character; the value of this is probably `"\\v"` in "normal" languages.
    + also `\\` is not a valid escape squence thus it's *not* an escape sequence and genuinely represents two slashes.
  + if the `\` is at the end of the string, it itself is retained. similar to the rule above, `"\"` is probably `"\\"` in other languages, but we don't do that here.
  quoted strings **cannot contain tab characters themselves**. (this is to simplify parsing.)
+ Zephyr don't care about other character encodings and would treat any tsv file as encoded in utf-8. for example if you want to have the value `你好世界` the file should contain the sequence `\xe4\xbd\xa0\xe5\xa5\xbd\xe4\xb8\x96\xe7\x95\x8c` instead of e.g. `\xc4\xe3\xba\xc3\xca\xc0\xbd\xe7` (which is in GB2312, not utf-8).

