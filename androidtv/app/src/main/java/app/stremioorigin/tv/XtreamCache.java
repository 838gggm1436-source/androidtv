package app.stremioorigin.tv;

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
