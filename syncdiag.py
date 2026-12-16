import sys, os, shutil
A='androidtv/app/src/main/java/app/stremioorigin/tv/AutoSync.java'
P='src/screens/player.c'
if sys.argv[1:]==['undo']:
    for f in (A,P): shutil.copy(f+'.bak-diag',f)
    sys.exit(print('UNDONE'))
o1='if (bs < 0.08 || z < 5.5 || bs < 1.3 * second) { why[0] = "weak"; return Double.NaN; }'
n1='if (bs < 0.08 || z < 5.5 || bs < 1.3 * second) { why[0] = String.format(java.util.Locale.ROOT, "W b%.2f z%.1f r%.1f L%.0f h%.2f/%.2f w%d", bs, z, second > 0 ? Math.min(99, bs / second) : 99, (off + (kMin + best) * (double) HOP_MS) / 1000, hA, hB, nW); return Double.NaN; }'
o2='return "No clear match found"; }'
n2='return w[0] ? w : "No clear match found"; }'
edits=[(A,o1,n1),(P,o2,n2)]
for f,o,n in edits:
    if open(f,encoding='utf-8').read().count(o)!=1: sys.exit('STOP: not found in '+f)
for f,o,n in edits:
    s=open(f,encoding='utf-8').read()
    shutil.copy(f,f+'.bak-diag')
    open(f,'w',encoding='utf-8').write(s.replace(o,n))
print('OK')
