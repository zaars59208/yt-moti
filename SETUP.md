# New customer setup checklist

Follow this for every customer. It takes about 45 minutes. Do it in a browser on **your PC or the customer's laptop**, logged in to the
customer's accounts. No Python is needed. The customer only needs their phone to receive verification codes.

Tip: open a **new browser profile** (Chrome → Profiles → Add) for each customer. Then the customer's
Google and GitHub logins never mix with yours or with other customers'.

---

## 0. One time only (your own template repo)

- [ ] In **your** repo, open Settings → General and tick **Template repository**.
- [ ] In your own repo, add the Variable `CHANNEL_NAME` = `Better Day by Day` so your own videos keep their name.

---

## 1. Before you start, collect from the customer

| Item | Example | Notes |
|---|---|---|
| Full name | | Accounts must be in the customer's name |
| Phone number (with WhatsApp) | | Google, GitHub and Groq send codes here |
| Channel name | `Mente Fuerte` | Printed on every video (`CHANNEL_NAME`) |
| Reference channel | `@MenteInteligente-t8l` | A similar Spanish channel to take topic ideas and video length from |
| Upload frequency | every 2 days | Every 1, 2 or 3 days |
| Voice | male (Mexico) | See the voice list in section 7 |
| Existing Gmail? | yes / no | Reuse it if they have one |

Tell the customer before you start:
- They will get several verification codes on their phone over the next hour and must send them to you.
- New channels **upload as private** until Google approves the API audit (section 4). That usually takes a few weeks.
- Earnings are not guaranteed. Monetization needs 1,000 subscribers and 4,000 watch hours, plus YouTube's approval.

---

## 2. Accounts (about 15 min)

Create each account with the customer's name and phone number. Save every password in the record sheet (section 10).

- [ ] **Gmail:** https://accounts.google.com/signup (skip if they have one)
- [ ] **YouTube channel:** sign in at youtube.com → profile icon → *Create a channel*, using the customer's channel name.
- [ ] **Verify the channel:** https://www.youtube.com/verify with an SMS code. Without this, custom thumbnails and videos over 15 minutes fail.
- [ ] **GitHub:** https://github.com/signup (only one free account per person, so it must be the customer's own)
- [ ] **Groq:** https://console.groq.com, sign in with Google → *API Keys* → *Create API Key* → copy `GROQ_API_KEY`
- [ ] **Pexels:** https://www.pexels.com/api/ → sign up → copy `PEXELS_API_KEY`
- [ ] **Pixabay:** https://pixabay.com/api/docs/ → sign up → the key is shown in the *Parameters* section → copy `PIXABAY_API_KEY`
- [ ] Optional, **Gemini:** https://aistudio.google.com/apikey → copy `GEMINI_API_KEY`. This gives a backup writer if Groq's daily limit runs out.

---

## 3. YouTube API access (about 10 min)

Do this logged in as the customer's Google account.

1. [ ] Open https://console.cloud.google.com → **New project** → name it, for example, `video-bot`.
2. [ ] Go to *APIs & Services → Library* → search **YouTube Data API v3** → **Enable**.
3. [ ] Go to *APIs & Services → OAuth consent screen*:
   - User type **External**, app name `video-bot`, and the customer's email for support and developer contact.
   - Scopes: skip.
   - Test users: add the customer's Gmail.
   - Then click **Publish app** so the status shows **In production**. ⚠️ If you skip this, the bot stops uploading after 7 days.
4. [ ] Go to *Credentials → Create credentials → OAuth client ID*:
   - Application type: **Web application**. Name: `video-bot`.
   - Under **Authorized redirect URIs**, click *Add URI* and paste exactly (no slash at the end):
     `https://developers.google.com/oauthplayground`
   - Click **Create**. Copy the **Client ID** (`YT_CLIENT_ID`) and the **Client secret** (`YT_CLIENT_SECRET`).
5. [ ] Get the refresh token in the browser. No Python is needed, so this works on the customer's laptop.
   - Open https://developers.google.com/oauthplayground
   - Click the **gear icon ⚙️** (top right) → tick **Use your own OAuth credentials** → paste the Client ID and Client secret → close the box.
     ⚠️ If you skip this, the Playground uses Google's own app and the token stops working after 24 hours.
   - On the left, in *Input your own scopes*, paste:
     ```
     https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly
     ```
     Click **Authorize APIs**.
   - Log in with the customer's account and pick **their channel**.
   - "Google hasn't verified this app" → *Advanced* → *Go to video-bot (unsafe)* → tick all boxes → *Continue*. This is normal, because the app belongs to the customer.
   - Back in the Playground, click **Exchange authorization code for tokens**. Copy the **Refresh token** (it starts with `1//`). That is `YT_REFRESH_TOKEN`.
6. [ ] Keep the 3 values (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`) only until you add them as GitHub secrets in section 6. Never send them over chat.

---

## 4. API audit, so videos can be public (5 min, then wait)

Until Google approves this, every upload stays **private**.

- [ ] Fill in https://support.google.com/youtube/contact/yt_api_form using the customer's details. Say it is a tool that uploads the channel owner's own original videos to their own channel.
- [ ] Until it's approved, set `YT_PRIVACY` = `private` (section 6). Then the customer publishes each video from the **YouTube Studio** app by changing *Visibility → Public*.
- [ ] When it's approved, change `YT_PRIVACY` to `public`.

---

## 5. Customer's repo (2 min)

Logged in to the **customer's** GitHub:

- [ ] Open your template: https://github.com/zaars59208/yt-motivational-reference
- [ ] **Use this template → Create a new repository**
  - Owner: the customer. Name: `video-bot`.
  - Visibility: **Public**. Public repos get unlimited free Actions minutes, while private ones get only 2,000 a month, which is about 15 long videos. Secrets stay hidden either way.
- [ ] In the new repo, go to the **Actions** tab and click *I understand my workflows, go ahead and enable them*.

---

## 6. Secrets and settings (5 min)

In the customer's repo, go to **Settings → Secrets and variables → Actions**.

**Secrets tab → New repository secret** (paste values with no spaces or extra lines):

- [ ] `GROQ_API_KEY`
- [ ] `PEXELS_API_KEY`
- [ ] `PIXABAY_API_KEY`
- [ ] `YT_CLIENT_ID`
- [ ] `YT_CLIENT_SECRET`
- [ ] `YT_REFRESH_TOKEN`
- [ ] `GEMINI_API_KEY` (optional)

**Variables tab → New repository variable:**

- [ ] `CHANNEL_NAME`: the customer's channel name
- [ ] `REFERENCE_CHANNEL_HANDLE`: for example `@MenteInteligente-t8l`
- [ ] `YT_PRIVACY`: `private` until the audit is approved (section 4)
- [ ] `MIN_HOURS_BETWEEN_UPLOADS`: `23` daily, `47` every 2 days, `71` every 3 days
- [ ] `TTS_VOICE`: see section 7

You can leave all other settings at their defaults (see the table in README.md).

---

## 7. Voices (Spanish)

| Voice | Sound |
|---|---|
| `es-MX-JorgeNeural` | Male, Mexico (default) |
| `es-MX-DaliaNeural` | Female, Mexico |
| `es-ES-AlvaroNeural` | Male, Spain |
| `es-ES-ElviraNeural` | Female, Spain |
| `es-AR-TomasNeural` | Male, Argentina |
| `es-CO-GonzaloNeural` | Male, Colombia |
| `es-US-AlonsoNeural` | Male, US Spanish |

---

## 8. First test (30–90 min, mostly waiting)

- [ ] In the customer's repo, go to **Actions → Auto motivational video → Run workflow**, tick **no_upload**, then **Run workflow**.
- [ ] Wait for a green ✓. Open the run, download the **video-…** file under *Artifacts*, and watch part of it.
  - Red ✗? Open the failed step and read the last lines. The most common causes are a wrong or space-padded key, or a channel that isn't verified.
- [ ] Run again with **force** ticked and **no_upload** unticked. This makes a real upload. Check that it appears in YouTube Studio.
- [ ] From now on, it uploads by itself every day at 15:00 UTC (8 PM Pakistan time) when the next video is due.

---

## 9. Hand over to the customer

- [ ] Install the **YouTube Studio** app on their phone and sign in.
- [ ] Install the **GitHub** app (optional), so they can see when a run fails.
- [ ] **Turn on the control page.** In the customer's repo, go to Settings → **Pages** → Source *Deploy from a branch* → Branch `main`, folder **`/docs`** → Save.
  After about 1 minute it is live at `https://<github-user>.github.io/video-bot/`.
- [ ] **Connect the customer's phone** (5 min, do it together). Open that link on their phone, logged in to their GitHub in the phone's browser, and follow the steps shown on the page:
  - Create a **fine-grained token**. Repository access: only `video-bot`. Permissions: **Actions** read and write, **Variables** read and write, **Contents** read-only. Expiration: the longest option.
  - Paste it and tap **Connect**. Then add the page to the home screen (browser menu → *Add to Home screen*), so it opens like an app.
  - The token is saved only on that phone. If it expires, the page asks for a new one. Note the expiry date in the record sheet.
- [ ] Show them the Urdu explainer at `https://<github-user>.github.io/video-bot/urdu.html`. It is also linked from the control page.
- [ ] Show them the page:
  - **Home:** status, when the next video is due, *Make a video now*, *Pause*, and recent runs.
  - **Videos:** every uploaded video, with a link to it.
  - **Settings:** channel name, reference channel, how often, privacy, voice, and more.
- [ ] Explain how to make a private video public in YouTube Studio, until the audit is approved.
- [ ] Explain how to pause: the **Pause** button on the control page. (It sets the Variable `BOT_PAUSED` = `1`.)

---

## 10. Record sheet (keep privately, one per customer)

Never put this in a GitHub repo.

```
Customer:              Phone:
Date set up:           Price / renewal date:
Gmail:                 Password:
GitHub user:           Password:
Repo URL:              https://github.com/<user>/video-bot
Channel URL:
Groq / Pexels / Pixabay logins:  (Google sign-in / password)
Google Cloud project:  video-bot
API audit sent on:            Approved on:
Control page:          https://<user>.github.io/video-bot/   Token expires:
Notes:
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `invalid_grant` on upload | Refresh token expired: the app was left in *Testing*, or the Playground was used without your own credentials. Publish the app (section 3.3), then redo section 3.5 and update `YT_REFRESH_TOKEN`. |
| `redirect_uri_mismatch` in the Playground | The OAuth client must be **Web application**, with the redirect URI exactly `https://developers.google.com/oauthplayground` (section 3.4). |
| Thumbnail upload fails | The channel isn't verified: https://www.youtube.com/verify |
| Groq `rate_limit` / tokens per day | Wait for the next day, or add `GEMINI_API_KEY` as a backup. |
| The workflow stopped running | GitHub disables scheduled workflows after 60 days with no commits. The bot's own history commits normally prevent this. If it happens, open Actions and click **Enable workflow**. |
| Video uploaded but private | Expected until the API audit is approved (section 4). |
| Control page says "key is wrong or expired" | Create a new token (section 9) and connect again. |
| Control page shows 404 | GitHub Pages isn't turned on (section 9), or wait 1–2 minutes after turning it on. |
| Nothing happened today | Not due yet (`MIN_HOURS_BETWEEN_UPLOADS`), or `BOT_PAUSED` = `1`. |
