import re,difflib,json,sys
a=open(sys.argv[1]).read();b=open(sys.argv[2]).read()
tok=lambda s:re.findall(r"[^'\"<>`]+|['\"<>`]",s)
A=tok(a);B=tok(b)
sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
out=[]
for op,i1,i2,j1,j2 in sm.get_opcodes():
  if op!='equal': out.append((''.join(A[i1:i2]),''.join(B[j1:j2])))
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
print(len(out),sum(len(x[0]) for x in out))
