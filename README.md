# Auto motivational videos

Uploads one Spanish motivational video every 48 hours to the channel it is connected to. Each video is **as long as the reference video it is inspired by**. It runs on GitHub Actions and uses only free services.

> **New customer?** This repo is a template. Click **Use this template → Create a new repository** in the customer's GitHub account, then follow the step-by-step checklist in **[SETUP.md](SETUP.md)** with that customer's own accounts. Upload history from the template is ignored automatically, so the new copy starts fresh.

| Step | Free tool |
|---|---|
| Topic research | YouTube Data API v3. It reads only the titles and lengths of the latest uploads from the reference channel (`REFERENCE_CHANNEL_HANDLE`, default `@MenteInteligente-t8l`). |
| Script + human-style rewrite | Groq free tier (`openai/gpt-oss-120b`), plus Google Gemini if you add a key |
| Voice | `edge-tts` (Microsoft neural voices, `es-MX-JorgeNeural` by default) |
| Footage | Pexels API, with Pixabay as the fallback |
| Stickers | Noto Emoji, including the flags of Spanish-speaking countries |
| Fonts | Cinzel, EB Garamond, IM Fell (Google Fonts) |
| Render | Pillow + ffmpeg |
| Upload | YouTube Data API v3 (resumable upload + custom thumbnail) |

## What a video looks like
Each video is laid out as an **open old book** with a leather cover, aged parchment pages and gold tooling.
- **Left page:** a *chapter card* with a wax seal that summarises the current part of the script, for example "CAPÍTULO II — LO QUE NO DEBES HACER". The card stays up for the whole section and changes when the topic changes.
- **Left page, bottom:** a **sticker** that matches what is being said. A new sticker replaces the old one every 10 seconds, so one is always visible. Flags appear when the narrator greets México, España, Argentina and other countries.
- **Right page:** the stock footage, shown as a framed *illustration plate* with a warm sepia look. The subtitles are written below it in ink.

## Setup (one time, about 20 minutes)

### 1. Free API keys
- **Groq:** https://console.groq.com/keys → `GROQ_API_KEY`
- **Gemini** (optional): https://aistudio.google.com/apikey → `GEMINI_API_KEY`. You need at least one of Groq or Gemini.
- **Pexels:** https://www.pexels.com/api/ → `PEXELS_API_KEY`
- **Pixabay** (optional): https://pixabay.com/api/docs/ → `PIXABAY_API_KEY`

### 2. YouTube API access
1. Go to https://console.cloud.google.com, create a project and enable **YouTube Data API v3**.
2. Under **OAuth consent screen**, choose External and add your Google account as a **Test user**. Then click **Publish app** ("In production"). If the app stays in Testing, the refresh token expires after 7 days.
3. Under **Credentials**, choose Create OAuth client ID → **Web application**, and add the redirect URI `https://developers.google.com/oauthplayground`. Copy the Client ID and Client secret (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`).
4. Get `YT_REFRESH_TOKEN` in the browser at https://developers.google.com/oauthplayground. Use your own OAuth credentials (gear icon), and the scopes `youtube.upload` and `youtube.readonly`. See [SETUP.md](SETUP.md), section 3, for every click.
5. Verify your channel at https://www.youtube.com/verify. Custom thumbnails don't work without this.

### 3. GitHub
1. Create the repo from this template (**Use this template**). Make it **public**. Public repos get unlimited free Actions minutes, but private repos get only 2,000 a month, and one long video can use 1–3 hours. Secrets stay hidden in a public repo. `.gitignore` keeps `client_secret.json` and `.env` out.
2. In the repo, go to Settings → Secrets and variables → Actions → **New repository secret** and add:
   `GROQ_API_KEY`, `PEXELS_API_KEY`, `PIXABAY_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`
   (plus `GEMINI_API_KEY` if you have one).
3. Optional **Variables** on the *Variables* tab of the same page. Leave any of them out to use the default.

   | Variable | Default | What it does |
   |---|---|---|
   | `CHANNEL_NAME` | *(empty)* | Channel name printed at the top of the right-hand book page |
   | `REFERENCE_CHANNEL_HANDLE` | `@MenteInteligente-t8l` | Channel used for topic ideas and video length |
   | `MIN_HOURS_BETWEEN_UPLOADS` | `47` | `47` = every 2 days, `23` = daily, `71` = every 3 days |
   | `BOT_PAUSED` | *(off)* | `1` stops the daily schedule (manual runs still work) |
   | `YT_PRIVACY` | `public` | `public`, `unlisted` or `private` |
   | `YT_CATEGORY_ID` | `22` | YouTube category (`22` People & Blogs, `27` Education) |
   | `TTS_VOICE` | `es-MX-JorgeNeural` | Any Spanish edge-tts voice, e.g. `es-ES-AlvaroNeural` |
   | `TTS_RATE` / `TTS_PITCH` | `-6%` / `-2Hz` | Voice speed and pitch |
   | `LENGTH_TOLERANCE` | `0.05` | ±5% of the reference length |
   | `REF_MIN_MINUTES` / `REF_MAX_MINUTES` | `5` / `60` | Skip reference videos outside this range |
   | `VIDEO_MIN_MINUTES` / `VIDEO_MAX_MINUTES` | `13` / `15` | Length when no reference video is available |
   | `TARGET_WORDS` | `1960` | Script length in words, used only when no reference video is available (default = middle of `VIDEO_MIN_MINUTES`–`VIDEO_MAX_MINUTES` × 140 words/min) |
   | `CLIP_SECONDS` | `7` | Seconds per stock clip |
   | `STICKER_SECONDS` | `10` | Seconds per sticker |
   | `SEPIA_FOOTAGE` | `1` | `0` keeps the footage in full color |
   | `MUSIC_VOLUME` | `0.10` | Background music volume |
   | `GROQ_MODEL` / `GEMINI_MODEL` | `openai/gpt-oss-120b` / `gemini-2.5-flash` | AI models |
4. Go to Actions → *Auto motivational video* → **Run workflow**. For your first test, tick **no_upload**, then download the MP4 from the run's artifacts.

The workflow checks every day at 15:00 UTC. It builds and uploads only when `MIN_HOURS_BETWEEN_UPLOADS` (default 47) hours have passed since the last upload, which gives one video every 2 days. Each upload is logged in `data/history.json`, and the bot commits that file back to the repo. The log prevents repeated topics and also keeps the scheduled workflow from being auto-disabled for inactivity.

## Mobile control page
`docs/index.html` is a phone-friendly control panel. Turn it on with Settings → Pages → branch `main`, folder `/docs`. From it, the channel owner can see runs and uploaded videos, start a video, pause or resume the bot, and change all the main settings. It talks directly to the GitHub API with a fine-grained token that is stored only in that phone's browser. See SETUP.md, section 9. `docs/urdu.html` is an Urdu page for customers that explains what they get. To show a WhatsApp contact button, set the `WHATSAPP` constant near the bottom of that file.

## Run locally
Put your keys in a `.env` file in the project root, one `KEY=value` per line. It is gitignored and loaded automatically.
```
python src/main.py --demo        # offline test, uses data/demo_script.json
python src/main.py --no-upload   # full pipeline with your keys, no upload
```
The output is in `build/video.mp4` and `build/thumbnail.jpg`.

## Video length: matched to the reference video
Each run picks **one** video from the reference channel: the newest one the bot hasn't matched yet. It skips Shorts (under 5 min) and live streams (over 60 min). The new video is about that video's length, within ±5% and at least ±1 minute. For example, a 40:12 reference gives a video between 38:11 and 42:13. The script is original. The reference video only supplies the broad theme and the target length. If the bot can't read the reference channel, it makes a 13–15 minute video.

How the length is hit:
1. The AI drafts an outline with about one chapter per 250 words (8 chapters for 13 min, about 22 for 40 min). It then writes each chapter separately to a fixed word budget. This pass also makes it sound human.
2. After the voice is generated, the real length is measured. If it's off by more than 8%, the script is resized using this voice's measured speed, and the voice is made again (up to two times).
3. Small differences are fixed by changing the speaking speed by a few percent. If nothing works, the run fails instead of uploading a video of the wrong length.

Every description gets YouTube chapter timestamps, one per chapter.

Long videos take a while. The script writing alone takes 10–15 minutes for a 40-minute video, because of Groq's free rate limits. Rendering takes about as long as the video itself, or longer. The workflow timeout is 340 minutes. If Groq's daily token limit for the main model runs out, the bot switches to `openai/gpt-oss-20b`.

## Important notes
- **New API projects upload as PRIVATE.** Google locks videos uploaded through an unaudited API project to private. To publish automatically as public, submit the free audit form: https://support.google.com/youtube/contact/yt_api_form. Until the audit is approved, change each video to Public in YouTube Studio.
- **The scripts are original.** The reference channel only supplies topic inspiration (its titles). The bot doesn't download or rewrite that channel's transcripts. Re-voiced copies of another creator's videos count as "reused content" on YouTube: they can't be monetized and can get copyright strikes.
- Background music is optional. Put CC0 or royalty-free `.mp3` files in `assets/music/`.
