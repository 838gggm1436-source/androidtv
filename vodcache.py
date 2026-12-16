import sys, shutil, os
D='androidtv/app/src/main/java/app/stremioorigin/tv/'
X,I,C,V,K=D+'XtreamAddon.java',D+'Iptv.java',D+'XtreamClient.java',D+'VideoPlane.java',D+'XtreamCache.java'
if sys.argv[1:]==['undo']:
    for f in (X,I,C,V): shutil.copy(f+'.bak-vod',f)
    if os.path.exists(K): os.remove(K)
    sys.exit(print('UNDONE'))
E={X:[
(r'static final long CACHE_MS = 10 * 60 * 1000L;', r'static final long CACHE_MS = 12 * 3600 * 1000L;'),
(r'static final class Show { Vid info = new Vid(); List<Ep> eps = new ArrayList<>(); }', r'''static final class Show { Vid info = new Vid(); List<Ep> eps = new ArrayList<>(); }
    /* a kind's whole list as kept on the device (XtreamCache): a record is read when asked */
    interface Lst { int size(); Vid get(int i); String name(int i); String cat(int i); long added(int i); }'''),
(r'default String episodeUrl(String episodeId, String ext) { return ""; }', r'''default String episodeUrl(String episodeId, String ext) { return ""; }
        default Lst vodList(boolean series) { return null; }
        default boolean update(int kind, boolean force) throws Exception { return false; }
        default int loaded(int kind) { return -1; }'''),
(r'int port() { return running && server != null ? server.getLocalPort() : 0; }', r'''int port() { return running && server != null ? server.getLocalPort() : 0; }
    volatile boolean forceUpdate; void updateNow() { forceUpdate = true; refresh(); }'''),
(r'/* IPTV-only fork: films and series are never fetched */', r'''try { vodCats(); serCats(); } catch (Exception e) { }
            for (int s = 0; s < 2; s++) { try { kind(s == 1); } catch (Exception e) { } }
            boolean fo = forceUpdate; forceUpdate = false;
            try { if (src.update(0, fo)) { liveB.reset(); synchronized (XtreamAddon.this) { cats = null; } liveAll(); } } catch (Exception e) { }
            for (int s = 0; s < 2; s++) { try { if (src.update(s + 1, fo)) { synchronized (XtreamAddon.this) { if (s == 0) vodCats = null; else serCats = null; } if (s == 0) vodCats(); else serCats(); kind(s == 1); } } catch (Exception e) { } }'''),
(r'v = countOf(vodB.snap == null ? null : vodB.snap.all, vodKept, vodRaw), e = countOf(serB.snap == null ? null : serB.snap.all, serKept, serRaw);', r'v = vcount(false), e = vcount(true);'),
(r'private static String catOf(Object o) {', r'''private int[] vcount(boolean series) {
        Kind k = kinds[series ? 1 : 0]; Map<String, int[]> by = k.by; Set<String> kept = series ? serKept : vodKept, raw = series ? serRaw : vodRaw;
        if (by == null) return new int[] { -1, src.loaded(series ? 2 : 1) };
        int all = k.size; if (kept == null || raw == null) return new int[] { -1, all };
        int n = 0; for (Map.Entry<String, int[]> e : by.entrySet()) if (shown(e.getKey(), kept, raw)) n += e.getValue().length; return new int[] { n, all };
    }
    private static String catOf(Object o) {'''),
(r'/* ---- data ---- */', r'''/* ---- films and series: the whole list on the device; the titles' places newest first, and each category's own ---- */
    private static final class Kind { volatile Lst lst; volatile Map<String, int[]> by; volatile int[] order, more; volatile int size; }
    private final Kind[] kinds = { new Kind(), new Kind() };
    private static final int PAGE = 100;
    private synchronized Kind kind(boolean series) throws Exception {
        Kind k = kinds[series ? 1 : 0]; Lst l = src.vodList(series);
        if (l == null) return k.by == null ? null : k;
        if (k.lst == l && k.by != null) return k;
        int n = Math.min(l.size(), (1 << 20) - 1); long[] key = new long[n];
        for (int i = 0; i < n; i++) key[i] = ((2147483647L - Math.max(0L, Math.min(2147483647L, l.added(i)))) << 20) | i;
        Arrays.sort(key); int[] ord = new int[n]; for (int i = 0; i < n; i++) ord[i] = (int) (key[i] & 0xFFFFF); key = null;
        String[] cs = new String[n]; HashMap<String, int[]> cnt = new HashMap<>();
        for (int i = 0; i < n; i++) { String c = l.cat(ord[i]); int[] a = cnt.get(c); if (a == null) { a = new int[1]; cnt.put(c, a); } a[0]++; cs[i] = c; }
        Map<String, int[]> by = new HashMap<>(); HashMap<String, int[]> at = new HashMap<>();
        for (Map.Entry<String, int[]> e : cnt.entrySet()) { by.put(e.getKey(), new int[e.getValue()[0]]); at.put(e.getKey(), new int[1]); }
        for (int i = 0; i < n; i++) { String c = cs[i]; by.get(c)[at.get(c)[0]++] = ord[i]; }
        k.order = ord; k.more = null; k.size = n; k.lst = l; k.by = by; return k;
    }
    private int[] moreIds(Kind k, List<Cat> cs, Set<String> raw, int cap) {
        int[] m = k.more; if (m != null) return m;
        Set<String> offered = new HashSet<>(); for (int i = cap; i < cs.size(); i++) offered.add(cs.get(i).id); if (raw == null) raw = new HashSet<String>();
        int[] tmp = new int[k.order.length]; int c = 0;
        for (int r : k.order) { String x = k.lst.cat(r); if (offered.contains(x) || !raw.contains(x == null ? "" : x)) tmp[c++] = r; }
        m = Arrays.copyOf(tmp, c); k.more = m; return m;
    }
    private String vidCatalog(boolean series, String catalogId, int skip) throws Exception {
        Kind k = kind(series); StringBuilder b = new StringBuilder("{\"metas\":[");
        if (k == null) return b.append("],\"hasMore\":false,\"cacheMaxAge\":0}").toString();
        List<Cat> cs = series ? serCats() : vodCats(); String pre = series ? "xts_" : "xtm_"; int cap = Math.min(MAX_CATS, cs.size()); int[] ids = null;
        if (catalogId.equals(pre + "more")) ids = moreIds(k, cs, series ? serRaw : vodRaw, cap);
        else { String id = catalogId.startsWith(pre) ? catalogId.substring(pre.length()) : catalogId; for (int i = 0; i < cap; i++) if (cs.get(i).id.equals(id)) { ids = k.by.get(id); break; } }
        if (ids == null) ids = new int[0];
        int end = Math.min(ids.length, skip + PAGE), from = Math.min(skip, end);
        for (int i = from; i < end; i++) b.append(i > from ? "," : "").append(card(k.lst.get(ids[i]), series));
        return b.append("],\"hasMore\":").append(end < ids.length).append(",\"cacheMaxAge\":300}").toString();
    }
    /* ---- data ---- */'''),
(r'private static final int MAX_FOUND = 3000;', r'private static final int MAX_FOUND = 3000, MAX_FOUND_V = 1000;'),
(r'List<Vid> a = new ArrayList<>(), z = new ArrayList<>(); if (kept == null || raw == null) return b.append("],\"cacheMaxAge\":60}").toString();',
 r'List<Integer> a = new ArrayList<>(), z = new ArrayList<>(); Kind kd = kind(series); if (kept == null || raw == null || kd == null) return b.append("],\"cacheMaxAge\":0}").toString();'),
(r'for (Vid v : vidAll(series).all) { if (!shown(v.catId, kept, raw)) continue; int r = rank(v.name, needle); if (r == 0) a.add(v); else if (r == 1) z.add(v); }',
 r'Lst ls = kd.lst; int ln = kd.size; for (int i = 0; i < ln && a.size() < MAX_FOUND_V; i++) { if (!shown(ls.cat(i), kept, raw)) continue; int r = rank(ls.name(i), needle); if (r == 0) a.add(i); else if (r == 1 && z.size() < MAX_FOUND_V) z.add(i); }'),
(r'a.addAll(z); for (int i = 0; i < Math.min(MAX_FOUND, a.size()); i++) b.append(i > 0 ? "," : "").append(card(a.get(i), series));',
 r'a.addAll(z); for (int i = 0; i < Math.min(MAX_FOUND_V, a.size()); i++) b.append(i > 0 ? "," : "").append(card(ls.get(a.get(i)), series));'),
(r'private String catalog(String type, String catalogId) throws Exception {', r'private String catalog(String type, String catalogId, int skip) throws Exception {'),
(r'else { boolean series = type.equals("series"); List<Vid> l = catalogVids(series, catalogId); int n = Math.min(MAX_CH, l.size()); for (int i = 0; i < n; i++) b.append(i > 0 ? "," : "").append(card(l.get(i), series)); }',
 r'else return vidCatalog(type.equals("series"), catalogId, skip);'),
(r'return catalog(type, id); }', r'''int skip = 0; if (seg.length > 4) { String e = dec(seg[4]); if (e.endsWith(".json")) e = e.substring(0, e.length() - 5); for (String part : e.split("&")) if (part.startsWith("skip=")) try { skip = Math.max(0, Integer.parseInt(part.substring(5).trim())); } catch (NumberFormatException x) { } }
                return catalog(type, id, skip); }'''),
(r'\"version\":\"1.1.0\"', r'\"version\":\"1.2.0\"'),
(r'\"types\":[\"tv\"]', r'\"types\":[\"tv\",\"movie\",\"series\"]'),
(r'k = catalogsOf(b, k, cs, "tv", "xt_", loose(liveB, liveRaw));', r'''k = catalogsOf(b, k, cs, "tv", "xt_", loose(liveB, liveRaw), false);
        List<Cat> vc = vodCats(), sc = serCats(); k = catalogsOf(b, k, vc, "movie", "xtm_", false, true); k = catalogsOf(b, k, sc, "series", "xts_", false, true);'''),
(r'private static int catalogsOf(StringBuilder b, int k, List<Cat> cs, String type, String pre, boolean loose) {', r'private static int catalogsOf(StringBuilder b, int k, List<Cat> cs, String type, String pre, boolean loose, boolean skip) {'),
(r'.append(esc(cs.get(i).name)).append("\"}");', r'.append(esc(cs.get(i).name)).append(skip ? "\",\"extra\":[{\"name\":\"skip\"}]}" : "\"}");'),
(r'.append("more\",\"name\":\"More\"}");', r'.append("more\",\"name\":\"More\"").append(skip ? ",\"extra\":[{\"name\":\"skip\"}]}" : "}");'),
(r'String[][] se = { { "tv", "xt_search", "IPTV \u00b7 Live TV" } };', r'String[][] se = { { "tv", "xt_search", "IPTV \u00b7 Live TV" }, { "movie", "xtm_search", "IPTV \u00b7 Movies" }, { "series", "xts_search", "IPTV \u00b7 Series" } };'),
],I:[
(r'private static XtreamAddon.Source sourceOf(final XtreamClient c) {', r'''private static XtreamAddon.Source sourceOf(final XtreamClient c) {
        XtreamCache.init(MainActivity.self == null ? null : new File(MainActivity.self.getFilesDir(), "data"));'''),
(r'public List<XtreamAddon.Cat> categories() throws Exception { JSONArray a = c.liveCategories();', r'public List<XtreamAddon.Cat> categories() throws Exception { if (true) return XtreamCache.cats(c, 0); JSONArray a = c.liveCategories();'),
(r'public List<XtreamAddon.Ch> channels(String cat) throws Exception { JSONArray a = c.liveStreams(cat);', r'public List<XtreamAddon.Ch> channels(String cat) throws Exception { if (cat == null) return XtreamCache.live(c); JSONArray a = c.liveStreams(cat);'),
(r'public List<XtreamAddon.Cat> vodCategories() throws Exception { return XtreamParse.cats(c.vodCategories()); }', r'public List<XtreamAddon.Cat> vodCategories() throws Exception { return XtreamCache.cats(c, 1); }'),
(r'public List<XtreamAddon.Cat> seriesCategories() throws Exception { return XtreamParse.cats(c.seriesCategories()); }', r'public List<XtreamAddon.Cat> seriesCategories() throws Exception { return XtreamCache.cats(c, 2); }'),
(r'public String episodeUrl(String epId, String ext) { return c.episodeUrl(epId, ext); }', r'''public String episodeUrl(String epId, String ext) { return c.episodeUrl(epId, ext); }
            public XtreamAddon.Lst vodList(boolean s) { return XtreamCache.list(c, s ? 2 : 1); }
            public boolean update(int kind, boolean force) throws Exception { return XtreamCache.update(c, kind, force); }
            public int loaded(int kind) { return XtreamCache.loaded(kind); }'''),
(r'static synchronized void refresh() { if (addon != null) addon.refresh(); }', r'''static synchronized void refresh() { if (addon != null) addon.refresh(); }
    static synchronized void update() { if (addon != null) addon.updateNow(); }'''),
],C:[
(r'JSONArray liveCategories() throws Exception {', r'''/* an action's answer as a stream (the caller closes it): the big lists are read as they come, never held whole */
    InputStream stream(String action) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(api(action)).openConnection();
        c.setConnectTimeout(20000); c.setReadTimeout(180000); c.setInstanceFollowRedirects(true);
        c.setRequestProperty("User-Agent", "IPTVSmartersPro"); c.setRequestProperty("Accept-Encoding", "gzip");
        int code = c.getResponseCode(); if (code != 200) throw new java.io.IOException("HTTP " + code);
        InputStream in = c.getInputStream(); return "gzip".equalsIgnoreCase(c.getContentEncoding()) ? new GZIPInputStream(in) : in;
    }
    JSONArray liveCategories() throws Exception {'''),
],V:[
(r'public static void iptvRefresh() { Iptv.refresh(); }', r'''public static void iptvRefresh() { Iptv.refresh(); }
    public static void iptvUpdate() { Iptv.update(); }'''),
]}
KJ = r'''package app.stremioorigin.tv;

import android.util.JsonReader;
import android.util.JsonToken;

import org.json.JSONArray;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.RandomAccessFile;
import java.io.Writer;
import java.nio.ByteBuffer;
import java.nio.MappedByteBuffer;
import java.nio.channels.FileChannel;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/* The account's lists (channels, films, series) kept on the device: downloaded once (streamed, never held whole), then opened from the
   file at every start; downloaded again after a week or when asked. A record is one line: id, category, added, rating, year, name, picture,
   container. A list is mapped from its file and its records read when asked: 190 000 films never sit in memory. */
final class XtreamCache {
    private XtreamCache() { }
    static final long MAX_AGE = 7L * 24 * 3600 * 1000;
    private static final String[] NAME = { "live", "films", "series" };
    private static volatile File dir;
    private static final Object[] upd = { new Object(), new Object(), new Object() };
    private static final Index[] idx = new Index[3];
    private static final int[] got = { -1, -1, -1 };

    static void init(File d) { if (d != null) { d.mkdirs(); dir = d; } }
    static int loaded(int k) { return got[k]; }
    private static String acct(XtreamClient c) {
        try { java.security.MessageDigest m = java.security.MessageDigest.getInstance("SHA-1"); byte[] d = m.digest((c.base + "|" + c.user).getBytes("UTF-8")); StringBuilder s = new StringBuilder(); for (int i = 0; i < 6; i++) s.append(String.format("%02x", d[i])); return s.toString(); }
        catch (Exception e) { return "x"; }
    }
    private static File file(int k, String ext) { File d = dir; return d == null ? null : new File(d, "xt_" + NAME[k] + "." + ext); }
    private static String clean(String s) {
        if (s == null) return ""; StringBuilder b = null;
        for (int i = 0; i < s.length(); i++) { char ch = s.charAt(i); if (ch == '\t' || ch == '\n' || ch == '\r') { if (b == null) b = new StringBuilder(s); b.setCharAt(i, ' '); } }
        return b == null ? s : b.toString();
    }
    private static boolean headerOk(File f, String a, int k) {
        if (!f.isFile()) return false;
        try (BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(f), "UTF-8"), 256)) { return ("XT2\t" + a + "\t" + k).equals(r.readLine()); } catch (Exception e) { return false; }
    }

    /* the list on the device, or null */
    static synchronized XtreamAddon.Lst list(XtreamClient c, int k) {
        String a = acct(c); Index ix = idx[k]; if (ix != null && ix.acct.equals(a)) return ix;
        File f = file(k, "lst"); idx[k] = null; if (f == null || !f.isFile()) return null;
        try { ix = Index.open(f, a, k); } catch (Exception e) { ix = null; }
        idx[k] = ix; if (ix != null && got[k] < 0) got[k] = ix.n; return ix;
    }
    /* downloads the list when it is missing, a week old or forced; an old one stays if the new cannot come. true: a new list is in */
    static boolean update(XtreamClient c, int k, boolean force) throws Exception {
        synchronized (upd[k]) {
            File f = file(k, "lst"); if (f == null) throw new IOException("no storage");
            String a = acct(c); boolean ok = headerOk(f, a, k);
            if (!force && ok && System.currentTimeMillis() - f.lastModified() < MAX_AGE) return false;
            File tmp = new File(f.getPath() + ".tmp"); int prev = got[k], n;
            try { n = download(c, k, tmp, a); } catch (Exception e) { tmp.delete(); got[k] = prev; if (ok) return false; throw e; }
            try { writeCats(c, k); } catch (Exception e) { }
            if (!tmp.renameTo(f)) { tmp.delete(); got[k] = prev; throw new IOException("the list could not be kept"); }
            synchronized (XtreamCache.class) { idx[k] = null; } got[k] = n; return true;
        }
    }
    static List<XtreamAddon.Ch> live(XtreamClient c) throws Exception {
        XtreamAddon.Lst l = list(c, 0); if (l == null) { update(c, 0, true); l = list(c, 0); } if (l == null) throw new IOException("no channels");
        int n = l.size(); ArrayList<XtreamAddon.Ch> out = new ArrayList<>(n);
        for (int i = 0; i < n; i++) { XtreamAddon.Vid v = l.get(i); out.add(new XtreamAddon.Ch(v.id, v.name, v.image, v.catId)); }
        return out;
    }

    /* the categories of a kind: from their file; asked of the panel only when there is none (and again with each new list) */
    static List<XtreamAddon.Cat> cats(XtreamClient c, int k) throws Exception {
        File f = file(k, "cat"); String a = acct(c);
        if (f != null && f.isFile()) { List<XtreamAddon.Cat> l = readCats(f, a); if (l != null) return l; }
        return writeCats(c, k);
    }
    private static List<XtreamAddon.Cat> readCats(File f, String a) {
        try (BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(f), "UTF-8"))) {
            if (!("XT2\t" + a).equals(r.readLine())) return null;
            List<XtreamAddon.Cat> l = new ArrayList<>(); String ln;
            while ((ln = r.readLine()) != null) { int t = ln.indexOf('\t'); if (t > 0) l.add(new XtreamAddon.Cat(ln.substring(0, t), ln.substring(t + 1))); }
            return l;
        } catch (Exception e) { return null; }
    }
    private static List<XtreamAddon.Cat> writeCats(XtreamClient c, int k) throws Exception {
        JSONArray j = k == 0 ? c.liveCategories() : k == 1 ? c.vodCategories() : c.seriesCategories();
        List<XtreamAddon.Cat> l = XtreamParse.cats(j); File f = file(k, "cat");
        if (f != null) { File tmp = new File(f.getPath() + ".tmp");
            try (Writer w = new BufferedWriter(new OutputStreamWriter(new FileOutputStream(tmp), "UTF-8"))) { w.write("XT2\t" + acct(c) + "\n"); for (XtreamAddon.Cat x : l) w.write(clean(x.id) + "\t" + clean(x.name) + "\n"); }
            tmp.renameTo(f); }
        return l;
    }

    /* ---- the download: the panel's answer read as it comes, one record at a time ---- */
    private static int download(XtreamClient c, int k, File tmp, String a) throws Exception {
        String action = k == 0 ? "get_live_streams" : k == 1 ? "get_vod_streams" : "get_series"; boolean series = k == 2; int n = 0; got[k] = 0;
        try (JsonReader r = new JsonReader(new InputStreamReader(c.stream(action), "UTF-8"));
             Writer w = new BufferedWriter(new OutputStreamWriter(new FileOutputStream(tmp), "UTF-8"), 1 << 16)) {
            r.setLenient(true); w.write("XT2\t" + a + "\t" + k + "\n");
            if (r.peek() == JsonToken.BEGIN_ARRAY) { r.beginArray(); while (r.hasNext()) { if (record(r, w, series)) got[k] = ++n; } r.endArray(); }
            else r.skipValue();
        }
        return n;
    }
    private static String val(JsonReader r) throws IOException {
        switch (r.peek()) {
            case STRING: case NUMBER: return r.nextString().trim();
            case BOOLEAN: return r.nextBoolean() ? "1" : "0";
            case NULL: r.nextNull(); return "";
            default: r.skipValue(); return "";
        }
    }
    private static boolean record(JsonReader r, Writer w, boolean series) throws IOException {
        if (r.peek() != JsonToken.BEGIN_OBJECT) { r.skipValue(); return false; }
        String id = "", cat = "", name = "", icon = "", cover = "", added = "", rating = "", year = "", rel = "", ext = "";
        r.beginObject();
        while (r.hasNext()) {
            String k = r.nextName();
            if (k.equals(series ? "series_id" : "stream_id")) id = val(r);
            else if (k.equals("category_id")) cat = val(r);
            else if (k.equals("name")) name = val(r);
            else if (k.equals("stream_icon")) icon = val(r);
            else if (k.equals("cover")) cover = val(r);
            else if (k.equals("added") || k.equals("last_modified")) { String v = val(r); if (added.isEmpty() || k.equals("added")) added = v; }
            else if (k.equals("rating") || k.equals("rating_5based")) { String v = val(r); if (rating.isEmpty() || k.equals("rating")) rating = v; }
            else if (k.equals("year")) year = val(r);
            else if (k.equals("releaseDate") || k.equals("release_date") || k.equals("releasedate")) rel = val(r);
            else if (k.equals("container_extension")) ext = val(r);
            else r.skipValue();
        }
        r.endObject();
        if (id.isEmpty()) return false;
        String img = XtreamParse.address(series ? (cover.isEmpty() ? icon : cover) : (icon.isEmpty() ? cover : icon));
        if (year.isEmpty()) year = XtreamAddon.year(rel);
        if (name.length() > 240) name = name.substring(0, 240);
        w.write(clean(id)); w.write('\t'); w.write(clean(cat)); w.write('\t'); w.write(String.valueOf(XtreamParse.num(added))); w.write('\t');
        w.write(clean(rating.length() > 8 ? rating.substring(0, 8) : rating)); w.write('\t'); w.write(clean(year.length() > 12 ? year.substring(0, 12) : year)); w.write('\t');
        w.write(clean(name)); w.write('\t'); w.write(clean(img.length() > 400 ? "" : img)); w.write('\t'); w.write(clean(ext.length() > 8 ? "" : ext)); w.write('\n');
        return true;
    }

    /* ---- a list's file, mapped: the start of each record kept, the records read when asked ---- */
    static final class Index implements XtreamAddon.Lst {
        final String acct; final int n; private final MappedByteBuffer mb; private final int[] st; private final int end;
        private Index(String acct, MappedByteBuffer mb, int[] st, int n, int end) { this.acct = acct; this.mb = mb; this.st = st; this.n = n; this.end = end; }
        static Index open(File f, String acct, int k) throws IOException {
            try (RandomAccessFile raf = new RandomAccessFile(f, "r")) {
                long len = raf.length(); if (len < 8 || len > Integer.MAX_VALUE) return null;
                MappedByteBuffer mb = raf.getChannel().map(FileChannel.MapMode.READ_ONLY, 0, len);
                int e = (int) len, p = 0; while (p < e && mb.get(p) != '\n') p++;
                byte[] hb = new byte[p]; for (int i = 0; i < p; i++) hb[i] = mb.get(i);
                if (!("XT2\t" + acct + "\t" + k).equals(new String(hb, "UTF-8"))) return null;
                p++; int[] st = new int[4096]; int cnt = 0;
                while (p < e) { if (cnt == st.length) st = Arrays.copyOf(st, cnt * 2); st[cnt++] = p; while (p < e && mb.get(p) != '\n') p++; p++; }
                return new Index(acct, mb, Arrays.copyOf(st, cnt), cnt, e);
            }
        }
        private byte[] rec(int i) {
            int s = st[i], e = i + 1 < n ? st[i + 1] - 1 : end - 1; byte[] b = new byte[Math.max(0, e - s)];
            ByteBuffer d = mb.duplicate(); d.position(s); d.get(b); return b;
        }
        private static String fld(byte[] b, int k) {
            int p = 0; for (; k > 0 && p < b.length; p++) if (b[p] == 9) k--;
            int q = p; while (q < b.length && b[q] != 9) q++;
            try { return new String(b, p, q - p, "UTF-8"); } catch (Exception e) { return ""; }
        }
        private static long num(String s) { try { return s.isEmpty() ? 0 : Long.parseLong(s); } catch (NumberFormatException e) { return 0; } }
        public int size() { return n; }
        public String name(int i) { return fld(rec(i), 5); }
        public String cat(int i) { return fld(rec(i), 1); }
        public long added(int i) { return num(fld(rec(i), 2)); }
        public XtreamAddon.Vid get(int i) {
            byte[] b = rec(i); XtreamAddon.Vid v = new XtreamAddon.Vid();
            v.id = fld(b, 0); v.catId = fld(b, 1); v.added = num(fld(b, 2)); v.rating = fld(b, 3); v.year = fld(b, 4); v.name = fld(b, 5); v.image = fld(b, 6); v.ext = fld(b, 7);
            return v;
        }
    }
}
'''
S={}
for f,l in E.items():
    S[f]=open(f,encoding='utf-8').read()
    for o,n in l:
        if S[f].count(o)!=1: sys.exit('STOP in %s: %s'%(os.path.basename(f),o[:80]))
for f,l in E.items():
    shutil.copy(f,f+'.bak-vod'); s=S[f]
    for o,n in l: s=s.replace(o,n)
    open(f,'w',encoding='utf-8').write(s)
open(K,'w',encoding='utf-8').write(KJ)
print('OK')
