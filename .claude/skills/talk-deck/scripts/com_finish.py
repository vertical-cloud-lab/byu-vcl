"""Finish out/deck-draft.pptx in PowerPoint itself (Windows, COM) -> out/deck.pptx, plus a PNG of every
slide in out/ppt/ for checking.

    set DECK_DIR=example && python scripts/com_finish.py

Every clip starts on a click, shapes named "build-<k>-..." appear on click k (Appear only), a clip named
"play-<k>-...-appear" appears and plays on click k, and there are no transitions. Clips hold their last
frame. Backup slides are hidden and grouped in a "backup" section after the main talk.
"""
import json, os, re
from pathlib import Path
import win32com.client as win

DECK = Path(os.environ.get("DECK_DIR", ".")).resolve()
sb = json.loads((DECK / "storyboard.json").read_text(encoding="utf-8"))
APPEAR, MEDIA_PLAY, ON_CLICK, WITH_PREV = 1, 83, 1, 2


def animate(sl):
    seq = sl.TimeLine.MainSequence
    while seq.Count:                       # start clean: python-pptx's default media timing is replaced
        seq.Item(1).Delete()
    items = []
    for j in range(1, sl.Shapes.Count + 1):
        sh = sl.Shapes(j)
        m = re.match(r"(build|play)-(\d+)-", sh.Name)
        if m:
            items.append((int(m.group(2)), 0 if m.group(1) == "build" else 1, j, sh))
    plan, cur = [], None
    for c, kind, _, sh in sorted(items, key=lambda x: (x[0], x[1], x[2])):
        trig = ON_CLICK if c != cur else WITH_PREV
        cur = c
        if kind == 0:
            plan.append((sh, APPEAR, trig))
        else:
            if sh.Name.endswith("-appear"):
                plan.append((sh, APPEAR, trig))
                trig = WITH_PREV
            plan.append((sh, MEDIA_PLAY, trig))
    set_timeline(seq, [(sh, fx, trig, 0.0, False) for sh, fx, trig in plan])


def set_timeline(seq, plan):
    """plan: (shape, effect, trigger, delay, hide). Effects are added first, then every media effect gets
    its play settings (no rewind: the last frame stays up), and only then the triggers and delays,
    because changing play settings resets every media effect on the slide to After Previous, no delay."""
    for sh, fx, trig, _, _ in plan:
        seq.AddEffect(sh, fx, 0, trig)
    for k, (sh, fx, trig, _, hide) in enumerate(plan, start=1):
        if fx == MEDIA_PLAY:
            ps = seq.Item(k).EffectInformation.PlaySettings
            ps.RewindMovie = False
            ps.HideWhileNotPlaying = hide
    for k, (sh, fx, trig, delay, _) in enumerate(plan, start=1):
        t = seq.Item(k).Timing
        t.TriggerType = trig
        t.TriggerDelayTime = delay


def main():
    app = win.Dispatch("PowerPoint.Application")
    app.Visible = True
    for j in range(app.Presentations.Count, 0, -1):          # a copy left open by an earlier run
        if Path(app.Presentations(j).FullName).parent == DECK / "out":
            app.Presentations(j).Close()
    pres = app.Presentations.Open(str(DECK / "out" / "deck-draft.pptx"), WithWindow=True)
    first_backup = None
    for i, s in enumerate(sb["slides"], start=1):
        sl = pres.Slides(i)
        animate(sl)
        sl.SlideShowTransition.EntryEffect = 0                   # ppEffectNone: no transitions
        sl.SlideShowTransition.AdvanceOnClick = -1
        sl.SlideShowTransition.AdvanceOnTime = 0
        if s.get("backup"):
            sl.SlideShowTransition.Hidden = -1
            first_backup = first_backup or i
    sp = pres.SectionProperties
    while sp.Count > 1:                   # the template's sections; the last one can't be deleted, so rename it
        sp.Delete(sp.Count, False)
    if sp.Count:
        sp.Rename(1, "talk")
    else:
        sp.AddBeforeSlide(1, "talk")
    if first_backup:
        sp.AddBeforeSlide(first_backup, "backup")
    out = DECK / "out" / "deck.pptx"
    pres.SaveAs(str(out))
    png = DECK / "out" / "ppt"
    png.mkdir(exist_ok=True)
    for i in range(1, pres.Slides.Count + 1):
        pres.Slides(i).Export(str(png / f"slide-{i:02d}.png"), "PNG", 1920, 1080)
    print("saved", out, pres.Slides.Count, "slides; backups from", first_backup)
    pres.Close()


if __name__ == "__main__":
    main()
