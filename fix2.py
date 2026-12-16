p='androidtv/app/src/main/java/app/stremioorigin/tv/VideoPlane.java'
s=open(p,encoding='utf-8').read()
a="ui.postDelayed(VideoPlane::reapplyText, 300);"
assert s.count(a)==1, "seek hook"
b='''ui.postDelayed(VideoPlane::kickText, 400);'''
s=s.replace(a,b)
a="private static void reapplyText() {"
assert s.count(a)==1, "reapply"
kick='''private static void kickText() {
        if (!wantText || player == null || selector == null) return;
        int k = -1;
        for (int j = 0; j < textGroups.size(); j++) {
            Format f = textGroups.get(j).getTrackFormat(textIdx.get(j));
            if (nz(f.language).equals(wantLang) && nz(f.label).equals(wantLabel)) { k = j; break; }
        }
        if (k < 0) return;
        final int kk = k;
        DefaultTrackSelector.Parameters.Builder off = selector.buildUponParameters().clearOverridesOfType(C.TRACK_TYPE_TEXT).setTrackTypeDisabled(C.TRACK_TYPE_TEXT, true);
        selector.setParameters(off);
        ui.postDelayed(() -> {
            if (!wantText || player == null || selector == null || kk >= textGroups.size()) return;
            DefaultTrackSelector.Parameters.Builder on = selector.buildUponParameters().setTrackTypeDisabled(C.TRACK_TYPE_TEXT, false)
                .setOverrideForType(new TrackSelectionOverride(textGroups.get(kk).getMediaTrackGroup(), textIdx.get(kk)));
            selector.setParameters(on);
            MainActivity.log("[video] subtitle track re-enabled after seek");
        }, 250);
    }
    '''
s=s.replace(a,kick+a)
open(p,'w',encoding='utf-8').write(s)
print("OK")
