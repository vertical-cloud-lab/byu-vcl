"""Keep only the public descriptive fields of yt-dlp's info JSON.

The full info JSON is not committed: its format URLs are signed for, and name, the IP address
that fetched them (the lab Pi's network). This keeps what describes the video.
Usage: python -I trim_metadata.py info.json comments.json out.json
"""
import json, sys

info = json.load(open(sys.argv[1]))
comments = json.load(open(sys.argv[2])) if len(sys.argv) > 3 else []
keep = ["id", "title", "channel", "channel_id", "channel_url", "uploader", "upload_date", "duration",
        "duration_string", "view_count", "like_count", "comment_count", "categories", "tags", "live_status",
        "availability", "description", "chapters", "webpage_url"]
out = {k: info.get(k) for k in keep}
out["counts_fetched_utc"] = "2026-12-23T21:13Z"
out["manual_subtitle_languages"] = sorted((info.get("subtitles") or {}).keys())
out["auto_caption_languages_count"] = len(info.get("automatic_captions") or {})
out["formats_used"] = {
    f["format_id"]: {k: f.get(k) for k in ("ext", "vcodec", "acodec", "width", "height", "fps", "abr", "tbr", "filesize")}
    for f in info.get("formats", []) if f.get("format_id") in ("250", "247")}
# Viewer comments: keep the text and like counts, drop handles (viewers are not the subject).
out["viewer_comments"] = [{"text": c.get("text"), "likes": c.get("like_count"), "is_reply": c.get("parent") != "root",
                           "by_speaker": c.get("author") == "@eddiejaoude"} for c in comments]
json.dump(out, open(sys.argv[-1], "w"), indent=1, ensure_ascii=False)
print("wrote", sys.argv[-1], "| chapters", len(out["chapters"] or []), "| comments", len(out["viewer_comments"]))
