# Small source fixes, applied before every build. Safe to run again: a fix already in place is skipped.
import sys

def patch(path, old, new, marker, label):
    s = open(path, encoding="utf-8").read()
    if marker in s:
        print("already:", label); return
    if old not in s:
        print("NOT FOUND:", label); sys.exit(1)
    open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))
    print("applied:", label)

SEARCH = "src/screens/search.c"

# 1) The system keyboard stays open on Space (and any key that is not an arrow):
#    Space reached the app as a Play/Pause key and closed the keyboard.
patch(SEARCH,
      "if (k == K_BACK) { if (S.q[0]) { type_key(NK + 1); return 1; } kbd_stop(); return 1; }\n    kbd_stop(); }",
      "if (k == K_BACK) { if (S.q[0]) { type_key(NK + 1); return 1; } kbd_stop(); return 1; }\n    if (k != K_LEFT && k != K_RIGHT && k != K_UP && k != K_DOWN) return 1; /* (Space and the rest: the keyboard stays) */\n    kbd_stop(); }",
      "(Space and the rest: the keyboard stays)",
      "keyboard stays open on Space")

# 2) Down from the keyboard button goes to the suggestions or the results
#    (the app's own keys are hidden, there is nothing to go down to).
patch(SEARCH,
      "if (k == K_DOWN) { S.kr = 0; return 1; }",
      "if (k == K_DOWN) { if (S.nsug) { S.zone = 1; S.si = 0; } else if (S.items.n) { S.zone = 2; S.ri = 0; } return 1; }",
      "if (S.nsug) { S.zone = 1; S.si = 0; } else if (S.items.n) { S.zone = 2; S.ri = 0; } return 1; }",
      "down goes to the results")
