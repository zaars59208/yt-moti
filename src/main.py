"""Pipeline: topic research -> AI script -> TTS -> stock footage -> old-book render -> YouTube upload.

    python src/main.py            # normal run (skips if the last upload was < 48h ago)
    python src/main.py --force    # ignore the 48h rule
    python src/main.py --demo     # offline test with data/demo_script.json, no upload
    python src/main.py --no-upload
"""
import argparse
import json
import shutil
import sys

import config
import history
import render
import tts
import writer
import youtube_api
from footage import build_track
from book import PW, PH

FALLBACK_TOPICS = [
    "La disciplina vence a la motivación", "Cómo dejar de procrastinar", "El poder de los hábitos pequeños",
    "Lo que nadie te dice sobre el éxito", "Cómo superar el miedo al fracaso", "La soledad que te hace fuerte",
    "Deja de buscar aprobación", "Cómo reinventarte después de los 30", "El arte de la paciencia",
]


def _rate_pct(rate):
    return float(rate.rstrip("%"))


def pick_reference(videos):
    """Newest reference-channel video we have not matched yet, with a usable length."""
    used = history.used_reference_ids()
    ok = [v for v in videos
          if config.REF_MIN_MINUTES * 60 <= v["seconds"] <= config.REF_MAX_MINUTES * 60]
    fresh = [v for v in ok if v["id"] not in used]
    return (fresh or ok or [None])[0]


def length_window(ref):
    """(min_seconds, max_seconds) for the new video."""
    if not ref:
        return config.VIDEO_MIN_MINUTES * 60, config.VIDEO_MAX_MINUTES * 60
    tol = max(60, ref["seconds"] * config.LENGTH_TOLERANCE)
    return ref["seconds"] - tol, ref["seconds"] + tol


def _fmt(sec):
    return f"{int(sec // 60)}:{int(sec % 60):02d}"


def voice_in_range(script, work, lo, hi, enforce=True):
    """Synthesize, then make sure the narration is lo..hi seconds long.

    1) If it is off by more than ~8%, resize the script using the real words-per-minute of this voice.
    2) If it is only slightly off, nudge the speaking rate (max +-10 points from the default).
    """
    mid = (lo + hi) / 2
    rate = config.TTS_RATE
    base = _rate_pct(config.TTS_RATE)
    rewrites = rate_changes = 0
    while True:
        narration, total, words, spans = tts.synthesize(script, work, rate)
        print(f"  narration {_fmt(total)} (need {_fmt(lo)}-{_fmt(hi)}), rate {rate}")
        if not enforce or lo <= total <= hi:
            return narration, total, words, spans
        n_gaps = len(script["sections"]) - 1
        gaps = n_gaps * tts.SECTION_GAP
        speech = total - gaps
        off = total / mid - 1
        if abs(off) > 0.08 and rewrites < 2:
            rewrites += 1
            wpm = writer.word_count(script) / (speech / 60)
            target = int(wpm * (mid - gaps) / 60)
            print(f"  resizing script to {target} words ({wpm:.0f} words/min)")
            writer.fit_length(script, target)
        elif rate_changes < 2:
            rate_changes += 1
            # duration scales with 1 / (1 + rate); aim for the middle of the window
            speed = (1 + _rate_pct(rate) / 100) * speech / (mid - gaps)
            new = int(max(base - 10, min(base + 10, round((speed - 1) * 100))))
            if f"{new:+d}%" == rate:
                break
            rate = f"{new:+d}%"
        else:
            break
    raise RuntimeError(f"Could not fit the video into {_fmt(lo)}-{_fmt(hi)} (got {_fmt(total)}).")


def _stamp(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec // 60 % 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def add_chapters(script, spans):
    """Put YouTube chapter timestamps (one per section) into the description.

    YouTube only turns them into chapters if the first is 0:00, there are at least 3,
    and each lasts >= 10 s, so very short sections are merged into the previous chapter.
    """
    chapters = []
    for i, (start, end) in enumerate(spans):
        label = (script["sections"][i].get("card_title") or f"Parte {i + 1}").strip()
        if chapters and (start - chapters[-1][0] < 10 or end - start < 10):
            continue
        chapters.append([0.0 if not chapters else start, label])
    if len(chapters) < 3:
        return
    block = "⏱️ Capítulos\n" + "\n".join(f"{_stamp(t)} {label}" for t, label in chapters)
    desc = script["description"].rstrip()
    lines = desc.split("\n")
    # keep the hashtag line last
    if lines and lines[-1].strip().startswith("#"):
        body, tags = "\n".join(lines[:-1]).rstrip(), lines[-1]
    else:
        body, tags = desc, ""
    room = 4900 - len(block) - len(tags) - 4  # youtube_api truncates at 4900; never cut the chapters
    script["description"] = "\n\n".join(x for x in (body[:room].rstrip(), block, tags) if x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--no-upload", action="store_true")
    args = ap.parse_args()

    if not (args.force or args.demo) and not history.is_due():
        print(f"Not due yet: last upload {history.hours_since_last_upload():.1f}h ago "
              f"(< {config.MIN_HOURS_BETWEEN_UPLOADS}h). Exiting.")
        return 0

    work = config.BUILD_DIR
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)

    yt = None if args.demo else youtube_api.client()

    print("1) Script")
    ref = None
    lo, hi = length_window(None)
    if args.demo:
        script = json.loads((config.DATA_DIR / "demo_script.json").read_text(encoding="utf-8"))
    else:
        videos = youtube_api.reference_videos(yt, config.REFERENCE_CHANNEL_HANDLE) if yt else []
        print(f"  {len(videos)} reference videos")
        ref = pick_reference(videos)
        lo, hi = length_window(ref)
        if ref:
            print(f"  matching reference '{ref['title']}' ({_fmt(ref['seconds'])}) -> {_fmt(lo)}-{_fmt(hi)}")
        else:
            print(f"  no usable reference video -> default {_fmt(lo)}-{_fmt(hi)}")
        target_words = int((lo + hi) / 2 / 60 * config.WORDS_PER_MINUTE)
        script = writer.write_script([v["title"] for v in videos] or FALLBACK_TOPICS, history.used_titles(),
                                     target_words, ref["title"] if ref else None)
    (work / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")

    print("2) Voice")
    narration, total, words, spans = voice_in_range(script, work, lo, hi, enforce=not args.demo)
    add_chapters(script, spans)
    (work / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")
    subs = tts.subtitle_chunks(words)
    print(f"  total {total / 60:.1f} min, {len(subs)} subtitle lines")

    print("3) Footage")
    footage = build_track(script, spans, total, PW, PH, work)

    print("4) Book pages")
    timeline = render.build_timeline(script, spans, total, subs)
    pages = render.render_pages(script, timeline, work)

    print("5) Compose video")
    video = render.compose(pages, footage, narration, total, work / "video.mp4")
    thumb = render.thumbnail(script, footage, work / "thumbnail.jpg")
    print("  ->", video)

    if args.demo or args.no_upload:
        return 0
    if not yt:
        print("Missing YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN, cannot upload.")
        return 1

    print("6) Upload")
    vid = youtube_api.upload(yt, video, script["title"], script["description"], script["tags"],
                             config.YT_PRIVACY, config.YT_CATEGORY_ID, config.LANGUAGE)
    print(f"  https://youtu.be/{vid}")
    youtube_api.set_thumbnail(yt, vid, thumb)
    history.add({"title": script["title"], "topic": script.get("topic", ""), "video_id": vid,
                 "seconds": round(total), "reference_id": ref["id"] if ref else None,
                 "reference_title": ref["title"] if ref else None})
    return 0


if __name__ == "__main__":
    sys.exit(main())
