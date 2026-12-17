#!/usr/bin/env python3
"""Fastest CSV Dedupe Sprint in Node: deliver the Node program.

The entry is the complete main.mjs program (999 characters, under
the 1,000-character cap). It is also kept as main.mjs in this repo
so it can be run and tested directly: node main.mjs < in.csv
"""

import os
from pathlib import Path

ENTRY = '// CSV dedupe: first wins, order+header kept.\n// quote-free rows: indexOf memchr jump; byte scan around\n// quotes (quoted , \\n "" survive), CRLF/blanks dropped.\n// Latin1 keys in Set: O(n), O(unique) RAM, no\n// split/parse/decode. Exact-record ("a",b!=a,b); hash-only\n// risks drops.\nlet S=new Set,{stdin,stdout:W}=process,O=\'\',b=Buffer.of(),q=0,f=1,i=0,j,m;\nconst emit=r=>{if(r.at(-1)==10)r=r.subarray(0,-1);if(r.at(-1)==13)r=r.subarray(0,-1);if(!r.length)return;\nconst k=r.toString(\'latin1\');if(!S.has(k)){S.add(k);O+=k+\'\\n\'}\nif(O.length>1<<16){W.write(O,\'latin1\');O=\'\'}};\nfor await(const ch of stdin){b=Buffer.concat([b,ch]);\nfor(;;){while(!q&&(j=b.indexOf(10,i))>=0&&!b.subarray(i,j).includes(34))\n{emit(b.subarray(0,j));b=b.subarray(j+1);i=0;f=1}\nm=0;for(;i<b.length;i++){\nif(b[i]==34){if(q){if(i+1>=b.length)break;b[i+1]==34?i++:q=0}else{q=f;f=0}}\nelse if(!q){if(b[i]==10){emit(b.subarray(0,i));b=b.subarray(i+1);i=0;f=1;m=1;break}\nelse f=b[i]==44}}\nif(!m)break}}\nemit(b);W.write(O,\'latin1\');\n'


def main() -> None:
    """Print the entry and save it for the grader."""
    assert len(ENTRY) <= 1000, len(ENTRY)
    print(ENTRY, end="")
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.txt").write_text(ENTRY, encoding="utf-8")


if __name__ == "__main__":
    main()
