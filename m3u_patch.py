import sys
E=[];A=[]
def e(p,o,n): E.append((p,o,n))
def a(p,t): A.append((p,t))

H='src/core/httpd.h'; C='src/core/httpd.c'
e(H,'void httpd_set_iptv_handler(int (*fn)(const char *s, const char *u, const char *p));','void httpd_set_iptv_handler(int (*fn)(const char *s, const char *u, const char *p));\n/* the commentary list page\'s Save: the list\'s address and its token ("" none); 1 = taken */\nvoid httpd_set_m3u_handler(int (*fn)(const char *url, const char *token));')
e(C,'"Fill in all three fields" };','"Fill in all three fields", "Commentary list", "Token (optional)", "Add the list" };')
e(C,'static int (*iptvFn)(const char *s, const char *u, const char *p);','static int (*iptvFn)(const char *s, const char *u, const char *p);\nstatic int (*m3uFn)(const char *url, const char *token);')
e(C,'static void handle(int fd) {',r'''static void m3u_page(Buf *b) {
  head(b, pt("Commentary list")); b_s(b, "<h1>"); hx(b, pt("Commentary list")); b_s(b, "</h1><p>"); hx(b, pt("It stays on this device only.")); b_s(b, "</p>");
  b_s(b, "<input id=\"l\" dir=\"ltr\" inputmode=\"url\" autocomplete=\"off\" autocapitalize=\"off\" spellcheck=\"false\" placeholder=\"https://\xe2\x80\xa6.m3u\">");
  b_s(b, "<input id=\"t\" dir=\"ltr\" style=\"margin-top:12px\" autocomplete=\"off\" autocapitalize=\"off\" spellcheck=\"false\" placeholder=\""); hx(b, pt("Token (optional)")); b_s(b, "\">");
  b_s(b, "<button id=\"b\">"); hx(b, pt("Add the list")); b_s(b, "</button><small id=\"m\"></small><script>"
    "function v(i){return document.getElementById(i).value.trim()}var m=document.getElementById(\"m\");document.getElementById(\"b\").onclick=function(){var x=new XMLHttpRequest();"
    "x.open(\"GET\",location.pathname+\"/set?l=\"+encodeURIComponent(v(\"l\"))+\"&t=\"+encodeURIComponent(v(\"t\")));"
    "x.onload=function(){m.textContent=x.status===204?"); js(b, pt("Saved. You can close this page.")); b_s(b, ":"); js(b, pt("That is not a playback link")); b_s(b, ";};"
    "x.onerror=function(){m.textContent="); js(b, pt("Can\xe2\x80\x99t reach the TV")); b_s(b, ";};x.send();};</script></body></html>");
}
static void handle(int fd) {''')
e(C,'&& strcmp(rest, "/iptv/set")) rest = NULL;','&& strcmp(rest, "/iptv/set") && strcmp(rest, "/m3u") && strcmp(rest, "/m3u/set")) rest = NULL;')
e(C,'&& strcmp(rest, "/iptv/set")) { pthread_mutex_lock(&mu); hits++;','&& strcmp(rest, "/iptv/set") && strcmp(rest, "/m3u/set")) { pthread_mutex_lock(&mu); hits++;')
e(C,'if (!strcmp(rest, "/iptv/set")) {',r'''if (!strcmp(rest, "/m3u/set")) { char l[2100], t[300]; qparam(q, "l", l, sizeof l); qparam(q, "t", t, sizeof t); pthread_mutex_lock(&mu); int (*fn)(const char *, const char *) = m3uFn; pthread_mutex_unlock(&mu); reply(fd, fn && fn(l, t) ? 204 : 400, NULL, NULL, 0); return; }
  if (!strcmp(rest, "/iptv/set")) {''')
e(C,'else if (!strcmp(rest, "/iptv")) iptv_page(&b);','else if (!strcmp(rest, "/iptv")) iptv_page(&b); else if (!strcmp(rest, "/m3u")) m3u_page(&b);')
a(C,'\nvoid httpd_set_m3u_handler(int (*fn)(const char *url, const char *token)) { pthread_mutex_lock(&mu); m3uFn = fn; pthread_mutex_unlock(&mu); }\n')

a('src/ui/qrcard.c',r'''
/* the commentary list typed on the phone: its address and its token (the token goes on the address as ?token=...) */
#include <strings.h>
static pthread_mutex_t m3Mu = PTHREAD_MUTEX_INITIALIZER;
static struct { char u[2100], t[300]; unsigned gen; } m3; static unsigned m3Gen0;
static int m3_save(const char *u, const char *t) {
  if (strncasecmp(u, "http://", 7) && strncasecmp(u, "https://", 8)) return 0;
  pthread_mutex_lock(&m3Mu); snprintf(m3.u, sizeof m3.u, "%s", u); snprintf(m3.t, sizeof m3.t, "%s", t); m3.gen++; pthread_mutex_unlock(&m3Mu); return 1; }
static int m3_check(void *ud) { (void)ud; pthread_mutex_lock(&m3Mu); int r = m3.gen != m3Gen0; pthread_mutex_unlock(&m3Mu); return r; }
int qrcard_m3u_result(char *out, size_t cap) {
  pthread_mutex_lock(&m3Mu); int ok = m3.gen != m3Gen0;
  if (ok) { m3Gen0 = m3.gen;
    if (m3.t[0]) snprintf(out, cap, "%s%s%s%s", m3.u, strchr(m3.u, '?') ? "&" : "?", strchr(m3.t, '=') ? "" : "token=", m3.t);
    else snprintf(out, cap, "%s", m3.u); }
  pthread_mutex_unlock(&m3Mu); return ok; }
void qrcard_show_m3u(void (*onClose)(void *ud), void *ud) {
  httpd_set_m3u_handler(m3_save);
  char url[600]; httpd_url("/m3u", url, sizeof url);
  pthread_mutex_lock(&m3Mu); m3Gen0 = m3.gen; pthread_mutex_unlock(&m3Mu);
  QrCardOpts o; memset(&o, 0, sizeof o);
  o.title = T("Type on your phone"); o.sub = T("Scan with your phone's camera, then type there"); o.url = url;
  o.check = m3_check; o.doneTitle = T("Saved"); o.doneSub = NULL; o.doneHold = 1.2f; o.onClose = onClose; o.ud = ud;
  qrcard_show(&o); }
''')

I='src/screens/iptv.c'
e(I,'R_FILE, R_LI0, R_LI1','R_FILE, R_LPHONE, R_LI0, R_LI1')
e(I,'case R_FILE: return T("Choose an M3U file");','case R_FILE: return T("Choose an M3U file"); case R_LPHONE: return T("Type on your phone");')
e(I,'int actionRow = r == R_PHONE ||','int actionRow = r == R_PHONE || r == R_LPHONE ||')
e(I,'    case R_PHONE: qrcard_show_iptv(phone_done, NULL); break;','    case R_PHONE: qrcard_show_iptv(phone_done, NULL); break;\n    case R_LPHONE: qrcard_show_m3u(lphone_done, NULL); break;')
e(I,'static void act(int r) {','void qrcard_show_m3u(void (*onClose)(void *), void *ud);\nint qrcard_m3u_result(char *out, size_t cap);\nstatic void lphone_done(void *ud) { (void)ud; char u[2100]; if (qrcard_m3u_result(u, sizeof u)) add_list(u); }\nstatic void act(int r) {')

R='/workspaces/androidtv/'
F={}
def g(p):
    if p not in F: F[p]=open(R+p,encoding='utf-8').read()
    return F[p]
for p,o,n in E:
    s=g(p); c=s.count(o)
    if c!=1: sys.exit("FAILED (nothing changed): %s : %r count=%d"%(p,o[:60],c))
    F[p]=s.replace(o,n)
for p,t in A: F[p]=g(p)+t
for p,s in F.items(): open(R+p,'w',encoding='utf-8').write(s)
print("OK: patched",len(F),"files")
