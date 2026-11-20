import re, sys
txt = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
start = re.search(r"=\s*\{", txt).end()
end = txt.index("};", start)
data = bytes(int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{2})", txt[start:end]))
open(sys.argv[2], "wb").write(data)
print("bytes:", len(data))