"""Re-create the walk frames that have solved poses (populate/sfm_poses.json) from take 2's videos.
usage: walkframes.py A.mp4 B.mp4 OUTDIR   (A = right hand ThrgsDuzFO0, B = left hand TAVhYo-cam0)"""
import csv, json, os, sys, cv2
A, B, out = sys.argv[1:4]
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
poses = json.load(open(root + "populate/sfm_poses.json"))
fr = {r["stem"]: r for r in csv.DictReader(open(root + "take2/frames.csv"))}
os.makedirs(out, exist_ok=True)
for tag, path in (("A", A), ("B", B)):
    want = {}
    for k in poses:
        stem, ph = k.split("_")
        if ph == tag: want[int(fr[stem]["frame_" + tag.lower()])] = k
    cap = cv2.VideoCapture(path); i = 0; left = set(want)
    while left:
        ok, f = cap.read()
        if not ok: break
        if i in left:
            f = cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA)
            cv2.imwrite(os.path.join(out, want[i] + ".jpg"), f, [cv2.IMWRITE_JPEG_QUALITY, 94]); left.discard(i)
        i += 1
    print(tag, len(want), "wanted,", len(want) - len(left), "written")
