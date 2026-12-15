package app.stremioorigin.tv;

import org.json.JSONArray;
import org.json.JSONObject;

import android.net.Uri;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.List;

/* IPTV for the native side (VideoPlane's static calls reach it): the Xtream account's local addon (XtreamAddon: live channels,
   films and series), a
   check of the account that runs on a thread (the screen reads loginState() each frame), and the commentary list
   (an M3U fetched and read on a thread, listLines() once it is in). No password or address is ever logged. */
final class Iptv {
    private static final int PORT = 43871;   /* tried first: the addon's address then stays the same between runs */
    private static XtreamAddon addon; private static XtreamClient client;
    private static volatile String loginState = "", listState = "", listText = "";

    private static XtreamAddon.Source sourceOf(final XtreamClient c) {
        XtreamCache.init(MainActivity.self == null ? null : new File(MainActivity.self.getFilesDir(), "data"));
        return new XtreamAddon.Source() {
            public List<XtreamAddon.Cat> categories() throws Exception { if (true) return XtreamCache.cats(c, 0); JSONArray a = c.liveCategories(); List<XtreamAddon.Cat> l = new ArrayList<>();
                for (int i = 0; i < a.length(); i++) { JSONObject o = a.optJSONObject(i); if (o != null) l.add(new XtreamAddon.Cat(o.optString("category_id"), o.optString("category_name"))); } return l; }
            public List<XtreamAddon.Ch> channels(String cat) throws Exception { if (cat == null) return XtreamCache.live(c); JSONArray a = c.liveStreams(cat); List<XtreamAddon.Ch> l = new ArrayList<>();
                for (int i = 0; i < a.length(); i++) { JSONObject o = a.optJSONObject(i); if (o == null) continue; String id = o.optString("stream_id"); if (id.isEmpty()) continue;
                    l.add(new XtreamAddon.Ch(id, o.optString("name"), o.optString("stream_icon"), o.optString("category_id"))); } return l; }
            public String url(String id, String ext) { return c.liveUrl(id, ext); }
            public String ext() { return c.ext; }
            /* films and series: the same account's other lists (XtreamParse reads what the panel answers) */
            public List<XtreamAddon.Cat> vodCategories() throws Exception { return XtreamCache.cats(c, 1); }
            public List<XtreamAddon.Vid> vodStreams(String cat) throws Exception { return XtreamParse.list(c.vodStreams(cat), false); }
            public XtreamAddon.Vid vodInfo(String id) throws Exception { return XtreamParse.vodInfo(c.vodInfo(id), id); }
            public String movieUrl(String id, String ext) { return c.movieUrl(id, ext); }
            public List<XtreamAddon.Cat> seriesCategories() throws Exception { return XtreamCache.cats(c, 2); }
            public List<XtreamAddon.Vid> seriesList(String cat) throws Exception { return XtreamParse.list(c.seriesList(cat), true); }
            public XtreamAddon.Show seriesInfo(String id) throws Exception { return XtreamParse.series(c.seriesInfo(id), id); }
            public String episodeUrl(String epId, String ext) { return c.episodeUrl(epId, ext); }
            public XtreamAddon.Lst vodList(boolean s) { return XtreamCache.list(c, s ? 2 : 1); }
            public boolean update(int kind, boolean force) throws Exception { return XtreamCache.update(c, kind, force); }
            public int loaded(int kind) { return XtreamCache.loaded(kind); }
        };
    }
    /* the addon running for this account; its port (0: it could not start) */
    static synchronized int start(String server, String user, String pass, boolean hideAdult) {
        if (addon != null) addon.stop();
        client = new XtreamClient(server, user, pass); addon = new XtreamAddon(sourceOf(client), hideAdult);
        return addon.start(PORT);
    }
    static synchronized int port() { return addon == null ? 0 : addon.port(); }
    static synchronized void stop() { if (addon != null) addon.stop(); addon = null; client = null; }
    static synchronized void refresh() { if (addon != null) addon.refresh(); }
    static synchronized void update() { if (addon != null) addon.updateNow(); }
    /* what the account holds, for the IPTV settings: "live \t films \t series \t liveAll \t filmsAll \t seriesAll" (the first three: what the app offers, the
       others: what the panel has; -1 where it is not read yet: the lists are fetched in the background, so ask again each frame or two); "" with no account */
    static synchronized String counts() { return addon == null ? "" : addon.counts(); }

    /* the account checked, then its addon started; loginState(): "busy", "ok" or "err:<reason>" */
    static void login(final String server, final String user, final String pass, final boolean hideAdult) {
        loginState = "busy";
        Thread t = new Thread(() -> {
            XtreamClient c = new XtreamClient(server, user, pass); String why = c.login();
            if (!why.isEmpty()) { loginState = "err:" + why; return; }
            synchronized (Iptv.class) { if (addon != null) addon.stop(); client = c; addon = new XtreamAddon(sourceOf(c), hideAdult); if (addon.start(PORT) == 0) { loginState = "err:The app could not open its local port"; return; } }
            loginState = "ok";
        }, "iptv-login");
        t.setDaemon(true); t.start();
    }
    static String loginState() { return loginState; }
    /* what the account says about itself once checked: "status \t expires (unix seconds) \t connections" */
    static synchronized String account() { return client == null ? "" : client.status + "\t" + client.expires + "\t" + client.maxConn; }

    /* the commentary list: fetched or read from a file, and parsed; listState(): "busy", "ok" or "err:<reason>"; listLines(): "name \t address \t group" per line.
       src: a link (http / https), a file's path on the device ("/sdcard/Download/list.m3u" or "file:///..."), a "content://" address, or
       a path under the app's own folder (the file the picker copied in) */
    static void loadList(final String srcs) {
        listState = "busy"; listText = "";
        Thread t = new Thread(() -> {
            /* the sources come one per line (the app keeps up to 8 lists): each is read in turn; every entry carries the number of its list as a 4th field */
            StringBuilder sb = new StringBuilder(); int k = 0, li = 0; String firstErr = "";
            for (String part : (srcs == null ? "" : srcs).split("\n")) {
                String s = part.trim(); if (s.isEmpty()) continue;
                int idx = li++;
                try {
                    for (M3u.Entry e : M3u.parse(readSource(s))) { sb.append(e.name.replace('\t', ' ').replace('\n', ' ')).append('\t').append(e.url).append('\t').append(e.group.replace('\t', ' ')).append('\t').append(idx).append('\n'); k++; }
                } catch (SecurityException e) { if (firstErr.isEmpty()) firstErr = "err:The file cannot be read: pick it with Choose a file";
                } catch (IllegalStateException e) { if (firstErr.isEmpty()) firstErr = String.valueOf(e.getMessage());
                } catch (java.io.FileNotFoundException e) { if (firstErr.isEmpty()) firstErr = "err:File not found";
                } catch (Exception e) { if (firstErr.isEmpty()) firstErr = "err:No connection"; }
            }
            if (k == 0) { listState = firstErr.isEmpty() ? "err:No streams found in this list" : firstErr; return; }
            listText = sb.toString(); listState = "ok";
        }, "iptv-list");
        t.setDaemon(true); t.start();
    }
    /* one source's text: a link, a file's path or a content:// address; a refusal is an IllegalStateException whose message is the "err:..." text */
    private static String readSource(String s) throws Exception {
        InputStream in; HttpURLConnection c = null;
        if (s.startsWith("content://")) { MainActivity a = MainActivity.self; if (a == null) throw new IllegalStateException("err:The app is not ready"); in = a.getContentResolver().openInputStream(Uri.parse(s)); }
        else if (s.startsWith("file://") || s.startsWith("/")) { String path = s.startsWith("file://") ? Uri.parse(s).getPath() : s; File f = path == null ? null : new File(path);
            if (f == null || !f.isFile()) throw new IllegalStateException("err:File not found"); if (!f.canRead()) throw new IllegalStateException("err:The file cannot be read: pick it with Choose a file"); in = new FileInputStream(f); }
        else { c = (HttpURLConnection) new URL(s).openConnection(); c.setConnectTimeout(15000); c.setReadTimeout(30000); c.setInstanceFollowRedirects(true);
            c.setRequestProperty("User-Agent", "StremioOrigin/1.1 (Android TV)");
            if (c.getResponseCode() != 200) throw new IllegalStateException("err:HTTP " + c.getResponseCode()); in = c.getInputStream(); }
        if (in == null) throw new IllegalStateException("err:File not found");
        ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; int n;
        while ((n = in.read(b)) > 0 && o.size() < 8 * 1024 * 1024) o.write(b, 0, n); in.close(); if (c != null) c.disconnect();
        return o.toString("UTF-8");
    }
    static String listState() { return listState; }
    static String listLines() { return listText; }

    /* ---- the M3U file picked on the device: the system's picker (MainActivity.pickM3u) hands its answer here; the file is copied
       into the app's own folder (data/commentary.m3u) so it can be read again at the next start without any permission ---- */
    private static volatile String pickedPath = "";   /* "" waiting or nothing asked, "busy" the picker is open, a path once copied, "err:<why>" */
    /* the picked file's own name (cleaned): each file is kept under a name of its own, so a second one never replaces the first */
    private static String pickedName(MainActivity a, Uri uri) {
        String n = "";
        try (android.database.Cursor q = a.getContentResolver().query(uri, new String[] { "_display_name" }, null, null, null)) { if (q != null && q.moveToFirst()) n = q.getString(0); } catch (Exception ignore) { }
        if (n == null || n.isEmpty()) n = String.valueOf(uri.getLastPathSegment());
        n = n.replaceAll("[^\\p{L}\\p{N}._-]", "_"); if (n.length() > 40) n = n.substring(0, 40);
        return n.isEmpty() ? "list" : n;
    }
    static void pickBegin() { pickedPath = "busy"; }
    static void pickFailed(String why) { pickedPath = "err:" + why; }
    static void pickDone(final MainActivity a, final Uri uri) {
        if (uri == null) { pickedPath = ""; return; }   /* (closed without choosing) */
        pickedPath = "busy";
        Thread t = new Thread(() -> {
            try {
                File dir = new File(a.getFilesDir(), "data"); dir.mkdirs(); String pn = "commentary_" + System.currentTimeMillis() + "_" + pickedName(a, uri); if (!pn.toLowerCase().endsWith(".m3u") && !pn.toLowerCase().endsWith(".m3u8")) pn += ".m3u"; File dst = new File(dir, pn), tmp = new File(dir, pn + ".tmp");
                InputStream in = a.getContentResolver().openInputStream(uri); if (in == null) { pickedPath = "err:File not found"; return; }
                long total = 0; try (FileOutputStream out = new FileOutputStream(tmp)) { byte[] b = new byte[16384]; int n; while ((n = in.read(b)) > 0 && total < 8L * 1024 * 1024) { out.write(b, 0, n); total += n; } } finally { in.close(); }
                if (total == 0) { tmp.delete(); pickedPath = "err:The file is empty"; return; }
                dst.delete(); if (!tmp.renameTo(dst)) { pickedPath = "err:The file could not be kept"; return; }
                pickedPath = dst.getAbsolutePath();
            } catch (Exception e) { pickedPath = "err:The file could not be read"; }
        }, "iptv-pick");
        t.setDaemon(true); t.start();
    }
    /* once, the answer: the copy's path (or "err:..."); "" while nothing new */
    static synchronized String picked() { String p = pickedPath; if (p.isEmpty() || p.equals("busy")) return p.equals("busy") ? "busy" : ""; pickedPath = ""; return p; }
}
