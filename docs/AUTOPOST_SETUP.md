# Autopost setup (official APIs, any number of accounts)

## Add an account (the easy way)

1. Dashboard → Settings → Autopost → **+ Add account**: pick the brand and platform. The
   dashboard adds it to `autopost/accounts.json` and shows the command for step 2.
2. On your PC, in this folder: `python autopost/tools/add_account.py <account id> <platform>`.
   Sign in when it asks. It copies the key and opens GitHub's "New secret" page.
3. On that page type the secret name it printed (for example `AP_HS_TH`), paste with Ctrl+V,
   press **Add secret**. Then press **Test keys** in the dashboard: it turns green in a few minutes.

Each account has its own secret `AP_<ACCOUNT ID>` (dashes become `_`). Page, Instagram and
Threads ids are found from the key, so nothing else needs typing.

Before step 2:
- **Threads**: in the Meta app (Threads use case → Roles → Threads Testers) add the new Threads
  account and accept the invite in the Threads app (Settings → Account → Website permissions).
- **Instagram / Facebook**: the Facebook account you sign in with must manage the Page, and the
  Instagram account must be a professional account linked to that Page.
- **YouTube**: sign in with the Google account that owns the channel.

The older single secrets (`AUTOPOST_SECRETS`, `AUTOPOST_YOUTUBE`) keep working for the first
PuranOjas accounts.

Videos post from `autopost/queue/` through each platform's own free API, run by GitHub Actions
every 15 minutes. No Buffer limit: add as many accounts and brands as you like.

| Platform | How | Limit per account (rolling 24 h) |
|---|---|---|
| Instagram | Reels through the Instagram Graph API | 50 posts |
| Facebook Page | Reels through the Graph API | 30 Reels |
| Threads | Video posts through the Threads API | 250 posts |
| YouTube | Shorts through the YouTube Data API | about 100 uploads per project |
| Snapchat | No public posting API: use the Downloads page in the dashboard | |

**Keep every token private.** Never paste a token in a chat, an issue or a commit. Tokens go
only into the GitHub secret `AUTOPOST_SECRETS`.

---

## 1. Meta app (Instagram, Facebook, Threads) — about 20 minutes

**Done already (13 Dec 2026):** app **Hidden Stone Autopost**, App ID `1499023702153194`, Threads app ID `1166702939084628`,
with Page, Instagram and Threads publishing permissions, redirect `https://localhost/`, and `puranojas` invited as a Threads Tester.
Start at *Facebook Page + Instagram token* below.

1. Go to <https://developers.facebook.com/apps> and press **Create app**.
   - Use case: **Other** → type **Business**. Name it "Hidden Stone Autopost".
2. In the app, **Add use cases**:
   - **Manage everything on your Page** (Facebook Pages API)
   - **Manage messaging & content on Instagram** → choose *API setup with Facebook login*
   - **Access the Threads API**
3. Your Instagram must be a **Professional (Creator or Business)** account linked to your
   Facebook Page (Instagram app → Settings → Account centre).
4. The app can stay in **Development mode**: that works for your own accounts with no review.
5. Copy the **App ID** and **App Secret** (App settings → Basic).

### Facebook Page + Instagram token (does not expire)

1. Open <https://developers.facebook.com/tools/explorer>, pick your app, and add the permissions:
   `pages_show_list, pages_read_engagement, pages_manage_posts, instagram_basic,
   instagram_content_publish, business_management`.
2. Press **Generate Access Token** and approve every Page and Instagram account you want.
3. On your computer, in this repo folder:
   ```
   pip install requests
   python autopost/tools/meta_setup.py
   ```
   It lists each Page, its Instagram account id, and saves a Page token that never expires.
   One Page token posts to both that Page and its Instagram.

### Threads token (lasts 60 days, refreshed automatically each month)

1. In the app's Threads use case: add permissions `threads_basic` and `threads_content_publish`,
   add `https://localhost/` as a **Redirect Callback URL**, and add your Threads account under
   **Roles → Threads Testers**. Accept the invite in Threads (Settings → Account → Website permissions).
2. Run `python autopost/tools/threads_setup.py` and follow the prompts.

## 2. YouTube — about 15 minutes, plus one approval form

1. <https://console.cloud.google.com> → new project "Hidden Stone Autopost".
2. **APIs & Services → Library** → enable **YouTube Data API v3**.
3. **OAuth consent screen**: External, fill the app name and your email, add yourself as a test
   user, then press **Publish app** (otherwise the token stops working after 7 days).
4. **Credentials → Create credentials → OAuth client ID → Desktop app**. Keep the Client ID and Secret.
5. Run `python autopost/tools/youtube_setup.py` and sign in with the channel's Google account.
6. **Important:** videos uploaded by a new, unverified project are locked to private until it passes
   YouTube's free audit. Send the form early:
   <https://support.google.com/youtube/contact/yt_api_form> (choose the audit option, describe
   "uploading my own channel's videos on a schedule").

## 3. Put the tokens in GitHub

Repo → **Settings → Secrets and variables → Actions → New repository secret**.

Name: `AUTOPOST_SECRETS`. Value (one JSON; account ids match `autopost/accounts.json`):

```json
{
  "meta_app_id": "YOUR_APP_ID",
  "meta_app_secret": "YOUR_APP_SECRET",
  "tokens": {
    "po-fb": "PAGE_TOKEN",
    "po-ig": "SAME_PAGE_TOKEN",
    "po-th": "THREADS_TOKEN",
    "po-yt": { "client_id": "…", "client_secret": "…", "refresh_token": "…" }
  }
}
```

Optional: a secret `GH_PAT` (a fine-grained token with **Secrets: read and write** on this repo)
lets the monthly job save refreshed Threads tokens by itself. Without it, run
`threads_setup.py` again once every ~55 days.

Then delete the `*_KEEP_PRIVATE*` files from your computer.

## 4. Test

Repo → **Actions → Autopost → Run workflow**:
- mode `check`: every account shows ok and when its token expires
- mode `dry-run`: lists what would post, posts nothing

## Adding another brand or account

1. Add an entry to `autopost/accounts.json` with a new id (e.g. `hs-ig`), the platform, and its
   `ig_user_id` / `page_id` / `threads_user_id` (printed by the setup tools).
2. Add its token under the same id in `AUTOPOST_SECRETS`.
3. Use that id in a queue file's `targets`.

## Queue files

`autopost/queue/<id>.json` — `due` (with +05:30), `video_url` (a public direct link),
and `targets` with the text for each account. Posting starts only when `hold` is false or
missing. Results land in `autopost/status/<id>.json`; a target that is posted is never posted
again. After 3 failures a target stops retrying until you clear its entry in the status file.
