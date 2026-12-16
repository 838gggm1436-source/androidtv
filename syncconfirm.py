import sys, shutil
A='androidtv/app/src/main/java/app/stremioorigin/tv/AutoSync.java'
if sys.argv[1:]==['undo']:
    shutil.copy(A+'.bak-confirm',A); sys.exit(print('UNDONE'))
o1='final int[] steps = { 2000, 3500, 5000 }; int si = 0; String last = "weak";'
n1='final int[] steps = { 2000, 2750, 3500, 4250, 5000, 5900 }; int si = 0; String last = "weak"; java.util.List<Double> seen = new java.util.ArrayList<>();'
o2='if (c.epoch != chan.epoch() || m.epoch != comm.epoch()) { fail(g, "interrupted"); return; }'
n2=o2+'\n                    if (!Double.isNaN(d)) { boolean ok = false; for (double x : seen) if (Math.abs(x - d) <= 400) ok = true; seen.add(d); if (!ok) { why[0] = "Not confirmed, try again"; d = Double.NaN; } }'
s=open(A,encoding='utf-8').read()
if s.count(o1)!=1 or s.count(o2)!=1: sys.exit('STOP: not found')
shutil.copy(A,A+'.bak-confirm')
open(A,'w',encoding='utf-8').write(s.replace(o1,n1).replace(o2,n2))
print('OK')
