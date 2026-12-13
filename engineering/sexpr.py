"""Read KiCad S-expressions as data; quoted escapes use JSON syntax."""
import json
import re
TOKEN=re.compile(r'\s*(\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+)')
def read(text):
    stack=[];root=None
    for match in TOKEN.finditer(text):
        token=match.group(1)
        if token=='(':
            item=[]
            if stack:stack[-1].append(item)
            elif root is not None:raise ValueError('Multiple roots')
            else:root=item
            stack.append(item)
        elif token==')':
            if not stack:raise ValueError('Unexpected close')
            stack.pop()
        else:
            if not stack:raise ValueError('Token outside root')
            if token.startswith('"'):value=json.loads(token)
            else:
                try:value=float(token) if '.' in token else int(token)
                except ValueError:value=token
            stack[-1].append(value)
    if stack:raise ValueError('Unclosed list')
    return root
def items(node,key):return [x for x in node if isinstance(x,list) and x and x[0]==key]
def one(node,key,default=None):return next(iter(items(node,key)),default)
def value(node,key,default=None):
    found=one(node,key)
    return found[1] if found and len(found)>1 else default
