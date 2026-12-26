# -*- coding: utf-8 -*-
"""打印指定行的 OP token 及其列位置。"""
import sys, io, tokenize
p = sys.argv[1]
want = int(sys.argv[2])
src = open(p, encoding='utf-8').read()
lines = src.split('\n')
print('RAW:', repr(lines[want - 1]))
try:
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.start[0] == want and tok.type == tokenize.OP:
            print('col %d  %r' % (tok.start[1], tok.string))
except Exception as e:
    print('tokenize error:', type(e).__name__, e)
