# -*- coding: utf-8 -*-
"""括号配平检查：打印每个逻辑行结束时的未闭合括号栈。"""
import sys, io, tokenize
p = sys.argv[1]
src = open(p, encoding='utf-8').read()
stack = []
pairs = {'(': ')', '[': ']', '{': '}'}
last = 0
try:
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.OP:
            if tok.string in pairs:
                stack.append((tok.string, tok.start))
            elif tok.string in ')]}':
                if stack:
                    stack.pop()
                else:
                    print('EXTRA CLOSE', tok.string, tok.start)
        if tok.type in (tokenize.NEWLINE, tokenize.ENDMARKER):
            if stack and tok.start[0] != last:
                print('line %d end: open %s' % (tok.start[0], stack))
            last = tok.start[0]
except Exception as e:
    print('tokenize error:', type(e).__name__, e)
print('FINAL open:', stack)
