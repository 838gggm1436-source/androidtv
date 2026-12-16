import sys, shutil
A='androidtv/app/src/main/java/app/stremioorigin/tv/AutoSync.java'
if sys.argv[1:]==['undo']:
    shutil.copy(A+'.bak-gap',A); sys.exit(print('UNDONE'))
o1='int si = 0; String last = "weak";'
n1=o1+' long lastEnd = 0;'
o2='if (c != null && m != null && c.len >= steps[si] && m.len >= steps[si]) {'
n2='if (c != null && m != null && c.len >= steps[si] && m.len >= steps[si] && (si == 0 || c.end - lastEnd >= 1000 || c.end < lastEnd)) { lastEnd = c.end;'
s=open(A,encoding='utf-8').read()
if s.count(o1)!=1 or s.count(o2)!=1: sys.exit('STOP: not found')
shutil.copy(A,A+'.bak-gap')
open(A,'w',encoding='utf-8').write(s.replace(o1,n1).replace(o2,n2))
print('OK')
