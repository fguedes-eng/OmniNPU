import re
p = r"sim\scale-sim-v3\scalesim\memory\double_buffered_scratchpad_mem.py"
s = open(p, "rb").read().decode("utf-8")
s2, n = re.subn(r"int\(max\((\w+)\)\)", r'int(__import__("numpy").max(\1))', s)
open(p, "wb").write(s2.encode("utf-8"))
print("substituições:", n)