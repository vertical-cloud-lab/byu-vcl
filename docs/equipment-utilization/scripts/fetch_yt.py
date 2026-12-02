"""List every public video + livestream on the lab's two YouTube channels, with live timing."""
import json, sys
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl")
from youtube.yt_service import get_youtube_service
yt = get_youtube_service("upload")
OUT = "/tmp/util/yt"
CHANNELS = {"hardware_streams": "UCZ5KNGkEEqDsRVn0Nlfn0IA", "byu_vcl": "UCKC7WzMu6QEh7O55zZlT2lw"}
calls = 0
def paged(fn, **kw):
    global calls
    items, tok = [], None
    while True:
        r = fn(pageToken=tok, **kw).execute(); calls += 1
        items += r.get("items", [])
        tok = r.get("nextPageToken")
        if not tok:
            return items
result = {}
for key, cid in CHANNELS.items():
    ch = yt.channels().list(part="snippet,contentDetails,statistics", id=cid).execute(); calls += 1
    uploads = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    pls = paged(yt.playlists().list, part="snippet,contentDetails", channelId=cid, maxResults=50)
    vids = paged(yt.playlistItems().list, part="contentDetails,snippet", playlistId=uploads, maxResults=50)
    ids = [v["contentDetails"]["videoId"] for v in vids]
    details = []
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,contentDetails,liveStreamingDetails,status,recordingDetails", id=",".join(ids[i:i+50]), maxResults=50).execute(); calls += 1
        details += r.get("items", [])
    # playlist membership
    membership = {}
    for p in pls:
        items = paged(yt.playlistItems().list, part="contentDetails", playlistId=p["id"], maxResults=50)
        membership[p["id"]] = {"title": p["snippet"]["title"], "count": p["contentDetails"]["itemCount"], "videoIds": [x["contentDetails"]["videoId"] for x in items]}
    result[key] = {"channel": ch["items"][0], "playlists": membership, "videos": details}
    print(key, "videos", len(details), "playlists", len(pls), flush=True)
json.dump(result, open(f"{OUT}/youtube.json", "w"))
print("api calls", calls)
