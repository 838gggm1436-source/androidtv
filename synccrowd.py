import sys, shutil
A='androidtv/app/src/main/java/app/stremioorigin/tv/AutoSync.java'
if sys.argv[1:]==['undo']:
    shutil.copy(A+'.bak-crowd',A); sys.exit(print('UNDONE'))
E=[
('private double accT, accL, accH, lp, prev, lpA = 0.02;',
 'private double accT, accL, accH, lp, prev, lpA = 0.02;\n        private double lp2, x1, x2, y1, y2, b0, a1, a2; private final double[] floor = new double[15]; private long nf, lastFeed; volatile int stalls;'),
('lp = prev = 0; na = 0; epoch++;',
 'lp = prev = 0; na = 0; epoch++; lp2 = x1 = x2 = y1 = y2 = 0; nf = 0; lastFeed = 0; stalls = 0;'),
('lpA = 1 - Math.exp(-2 * Math.PI * 150.0 / r); reset(); }',
 'lpA = 1 - Math.exp(-2 * Math.PI * 100.0 / r); double w0 = 2 * Math.PI * Math.min(3800.0, r * 0.4) / r, al = Math.sin(w0) / 8, a0 = 1 + al; b0 = al / a0; a1 = -2 * Math.cos(w0) / a0; a2 = (1 - al) / a0; reset(); }\n            long now = android.os.SystemClock.elapsedRealtime(); if (lastFeed != 0 && now - lastFeed > 700) stalls++; lastFeed = now;'),
('lp += lpA * (m - lp); double hi = m - prev; prev = m;',
 'lp += lpA * (m - lp); lp2 += lpA * (lp - lp2); double bp = b0 * (m - x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = m; y2 = y1; y1 = bp;'),
('accT += m * m; accL += lp * lp; accH += hi * hi;',
 'accT += m * m; accL += lp2 * lp2; accH += bp * bp;'),
('env[0][i] = lg(accT / accN);',
 'floor[(int) (nf++ % floor.length)] = accT / accN; double mn = floor[0]; for (int q = 1; q < Math.min(nf, floor.length); q++) mn = Math.min(mn, floor[q]); env[0][i] = lg(mn);'),
('cc[f] = hp(c.env[f]); mm[f] = hp(m.env[f]);',
 'cc[f] = hp(c.env[f], f == 0 ? 150 : 25); mm[f] = hp(m.env[f], f == 0 ? 150 : 25);'),
('private static float[] hp(float[] x) {', 'private static float[] hp(float[] x, int k) {'),
('int n = x.length, k = 25;', 'int n = x.length;'),
('score[ki] = (sum[0][ki] + sum[1][ki]) / n;',
 'score[ki] = (sum[0][ki] + sum[1][ki]) / n * Math.sqrt((double) n / maxCnt);'),
('h%.2f/%.2f w%d"', 'h%.2f/%.2f s%d/%d"'),
('hA, hB, nW); return', 'hA, hB, Math.min(9, chan.stalls), Math.min(99, comm.stalls)); return'),
]
s=open(A,encoding='utf-8').read()
for o,n in E:
    if s.count(o)!=1: sys.exit('STOP: '+o)
for o,n in E: s=s.replace(o,n)
shutil.copy(A,A+'.bak-crowd')
open(A,'w',encoding='utf-8').write(s)
print('OK')
