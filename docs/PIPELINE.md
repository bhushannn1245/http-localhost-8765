# PuranOjas pipeline (source of truth for scheduled runs)

## MANUAL UPLOADING (owner rule 15 Dec 2026) - read first, overrides everything below
The owner uploads every video by hand. Never post, schedule or edit anything on any social platform
(no Buffer, no GitHub autopost queue, no API uploads, no SEO edits on live videos, no Windsor).
When a video is ready: save it full quality to the owner's PC folder G:\Download\Mythology\Ready for upload
(file name "<Brand> - <Title>.mp4"), add it to the dashboard Manual section with a preview, a download
and a complete SEO pack per social media (YouTube, Instagram, Facebook, Threads, Snapchat: title,
caption/description, keywords, exactly 5 strong hashtags). The owner presses "Submitted" per platform.
GitHub only reads numbers once a day (autopost/metrics) for the dashboard insights.

## Windsor removed (owner rule 14 Dec 2026) - read first
Do NOT use the Windsor.ai connector for anything (numbers, posting, scheduling, SEO edits). Use:
- Numbers: autopost/metrics/<account>.json (official APIs, refreshed by the GitHub run; push autopost/check_request.json to refresh).
- Posting/scheduling: Buffer (YouTube max 2 a day on the free plan, Instagram, Facebook; max 10 scheduled) and the GitHub autopost queue + timer (Threads, and Instagram/Facebook beyond Buffer's limit). Each queue target can have its own "due" time.
- YouTube beyond 2 Shorts a day: the official API uploads stay private until Google's API audit; until then keep YouTube to 2 Shorts a day (or the owner publishes extra ones by hand).
- SEO edits on live videos: autopost/seo/apply.json (YouTube needs the force-ssl key: add_account.py po-yt youtube).
Older sections below that mention Windsor are out of date.

Channel PuranOjas: Hindi mythology, global audience. Style rules: docs/STYLE.md (follow exactly).
Accounts (Windsor.ai for Social Media connector): YouTube 182964 · Instagram 17841474055112705 · Facebook page 1472760922591382 · Threads 41209539291970441. Snapchat: manual only.
Voice: ElevenLabs Viraj (voice_id 3AMU7jXQuQa3oRvRqUmb), model eleven_v4, 1 take. If remaining credits < cost of the job, use the offline Kokoro voice (kokoro-onnx, hm_omega) instead and say so.
Studio (schedule + post records): https://claude.ai/artifact/7J6M31VoPfUNiT56Jte9Nh (artifact 32f9c531-6496-4aae-8ac2-2382d24038e2), db doc studio/content (posts list). Growth dashboard: https://claude.ai/artifact/URbQHULoYCsAfUHZyrdRQ8.

## Recording every post in Studio (so the Library page shows every video and poster)
- When a post is created: make a small preview copy of the video (720x1280 or 1280x720, 30fps, ~1.8 Mbps, under 30 MB) and upload it to the Studio artifact with upload_asset as the post's media {id, url:'/_blob/<id>', type:'video/mp4', name} so it plays in Studio; upload its cover / poster JPG to the Studio artifact with upload_asset and save it on the post as cover {id, url:'/_blob/<id>', type, name}.
- After each upload: set upload[platform] = 'uploaded' (or 'scheduled'), add links[platform] = the live URL, and yt_id / ig_id (YouTube video id, Instagram media id) so Library shows views. Status 'posted' once every platform is out.
- Always read studio/content first and write it back with its version (ifVersion); change only the posts you touched.
- Every message to the owner after posting ends with both links: Studio Library https://claude.ai/artifact/7J6M31VoPfUNiT56Jte9Nh#library and Growth dashboard https://claude.ai/artifact/URbQHULoYCsAfUHZyrdRQ8.

## Must-have in EVERY video (user rule 2026-12-12)
- Burned-in English story captions from start to end (docs/STYLE.md section 4e: ALL CAPS, 4-5 words per line, Cinzel, light shadow, safe band, never on faces). A video without the caption track fails QA and must not be offered for posting.

## Cadence (user decision 2026-12-12, updated)
- Every day: 1 reel/Short (9:16, 1080x1920, 60fps, 60-90 s) + 2 stories.
  - Story 1 = the day's video as a story (a 30-45 s cut of the reel with its captions, 9:16) posted ~15 min after the reel.
  - Story 2 = a poster: the daily poster (8:30 AM IST), OR an achievement poster when a milestone was reached (see Achievements).
- Reel slot: 7:30 PM IST (8:30 PM on Saturday).
- Make content ONE DAY AHEAD: the daily run (12:41 PM) makes tomorrow's reel + stories and asks for approval, so there is a full day of buffer.
- 1 long horizontal YouTube video per week: 16:9, 1920x1080, 60fps, 12-15 minutes. Publish Saturday 10:30 AM IST.

## Achievements (milestones)
- Milestones for followers/subscribers on every platform: 10, 25, 50, 100, 250, 500, 1K, 2.5K, 5K, 10K, 25K, 50K, 100K... and total views 1K, 10K, 100K, 1M.
- Each daily run reads the current counts (Windsor get_data). If a milestone is crossed that is not yet in Studio `achievements`, make an achievement poster (granth-scroll English text, e.g. 'THANK YOU! 100 SUBSCRIBERS', the channel puppet art, Om/gold glow), use it as Story 2 (and a feed/Threads post), and append {id, date, platform, metric, value, title, post_id, posted} to `achievements` in studio/content.

## 30-day goal (set 2026-12-12, ends 2027-01-11): monetization
- YouTube Partner Program (current rules until 1 Feb 2027): 1,000 subscribers + 10M Shorts views in 90 days (or 4,000 watch hours). Instagram 1,000 followers, Facebook 1,000 follows (+ Facebook Content Monetization interest form).
- Studio shows the pace needed per day (goals.monetization_30). Every daily run's message ends with one line: progress vs the 30-day target.

## Daily reel run
1. Topic: new, trending/festival mythology story; never repeat (check used_topics in Studio db and docs/TOPICS.md).
2. Verify facts in the scripture; note the exact source.
3. Hindi script 60-90 s: hook first line, question + CTA at the end, no dates.
4. Voice (Viraj, 1 take) -> save MP3. Never alter it afterwards.
5. Align (engine/align.py) -> scenes + phrases. English caption translation, 4-5 words/line, ALL CAPS (engine/captions.py).
6. Build scenes from the engine library (engine/lib.py, base.py; episode folder episodes/<slug>/scenes.py), render 1080x1920 60fps, SFX + background music by mood.
7. QA: captions present for every spoken phrase, voice untouched, ~-14 LUFS, no Devanagari on screen, captions never on faces, no dates, no other text.
8. Cover + 2 story posters. SEO pack (English only; YT title <=100 with #Shorts, description: hook line + story + CTA + subscribe + scriptural source + exactly 5 matching hashtags; tags <=500 chars; category 27 Education). NO 'AI-generated' disclaimer text anywhere.
9. Commit code to main (episodes/<slug>/). Put media in the `media` branch under queue/ (orphan branch, force-push, keep only unposted files) -> public links https://raw.githubusercontent.com/bhushannn1245/http-localhost-8765/media/queue/<file>.
10. Add the post to Studio db with date/time, platforms, status 'ready'.
11. Ask the user (push notification + message) to approve today's posts, listing title, time and platforms. Do not publish anything without their yes in this run.
12. After yes (preferred route: Buffer, which posts at the exact time by itself and sets the AI toggle): Buffer org 6b1bd15101ee40c868568599, channels Instagram 6b1d23b35ead0a865da73e67, Facebook 6b1d24425ead0a865da742b3, YouTube 6b1d24f65ead0a865da74815. Upload media with Buffer upload_asset (url = the raw GitHub link), then create_post mode customScheduled with dueAt in +05:30: Instagram reel (metadata.instagram type reel, shouldShareToFeed true, isAiGenerated true), Instagram/Facebook stories (type story), YouTube (metadata.youtube type short or regularVideo, title, categoryId 27, isAiGenerated true, madeForKids false). Free plan: max 10 scheduled posts at a time, 3 channels - keep the queue small. Threads is not in Buffer: post it with Windsor at the slot. If Buffer refuses a post, fall back to Windsor as below.
   Windsor fallback: YouTube upload_video (private + publish_at slot, made_for_kids false, category 27); Instagram create_video_post as Reel with is_ai_generated=true; Facebook create_reel; Threads create_image_post with the cover. Then remind the user to switch on the AI toggle where the API can't (YouTube Studio 'Altered or synthetic content', Facebook 'AI info'), or do it in the browser if the user asked. Mark Studio statuses; remove posted media from the queue.

## Weekly long video run (Thursday, publish Saturday 10:30 AM)
Same as the reel, but 16:9 1920x1080, 12-15 min script (8-12 chapters), captions in the low-third safe band suited to 16:9, clickable 1280x720 thumbnail, YouTube only. Video files over 100 MB: re-encode (CRF/bitrate) to fit under 100 MB for the connector upload.
Tooling for the long video (first used for episodes/nachiketa-yama-secret):
- Run every script with PO_WIDE=1 (engine/lib.py then lays out 1280x720, rendered at 1.5x = 1920x1080). Ground line y~660; keep faces above y~560. Captions = v11 lemon scroll (captions_scroll.py, safe='wide' band at 88.5% height, auto-scaled 1.48x for 16:9; line splitting with captions.MAX_CHARS = 38). Finale bright and in full colour, no fade to black.
- ElevenLabs takes max 5000 characters per request: voice the script in 2 parts (split at a chapter), 1 take each (~0.5 credit/char on eleven_v4), join with 0.8 s silence. Never edit the takes.
- Align each part with engine/align_long.py (per-paragraph duration scoring, no drift), offset part 2, then prep_captions.py spreads words over actual speech time.
- Render in 2 parallel halves (~0.15-0.2 s per frame per core), concat, mux mix.wav (voice + SFX 13 dB under, loudnorm -14 LUFS), final x264 2-pass at ~950 kbps so ~12.5 min stays under 100 MB.

## Weekly reach check (Monday)
Pull 30-day stats (YouTube views + traffic source, Instagram views/reach/shares/saves). Low reach = under 25% of the channel median for its age. Draft new title/description/tags (packaging only, never facts), show old vs new, apply only after the user's yes (YouTube update_video_details; Facebook update_post; Instagram caption: give it to the user to paste). Max one rewrite per video per week; log in Studio notes.


## Background music (user rule 2026-12-12)
Every Short and every long video gets background music under the Hindi voice, matched to the story:
- Give each script paragraph a mood letter: r = Rahasya (mystic: hook, secret, curse, night), v = Veer (heroic: power, battle, flight, growth), b = Bhakti (devotional: lesson, blessing, ending).
- `python3 engine/music.py timing.json r,r,v,...,b music.wav` then mix with the ffmpeg line in engine/music.py (music 0.14 for Shorts, 0.13 for long videos - low volume, user rule, sidechain-ducked under the voice). The voice-over itself is never changed.
- Original real-instrument scores only (engine/music_scores.py, FluidR3 GM soundfont: sitar, flute, strings, choir, harp, horns, taiko; needs apt fluidsynth fluid-soundfont-gm + pip mido); never ElevenLabs music (credits) - never download music (copyright claims block monetization).
- Story 1 (video cut) keeps the same mix, with a 1.4 s audio fade at the end.


## No posters (owner rule 13 Dec 2026)
Do NOT make posters of any kind (daily, festival or achievement posters). Stories are only the 30-45 s video cut of each reel, posted 15 min after the reel. Achievements are only recorded in Studio, not posted.

## Hidden Stone Dashboard (replaces PuranOjas Studio, 13 Dec 2026)
Same artifact: https://claude.ai/artifact/7J6M31VoPfUNiT56Jte9Nh (slug 32f9c531-6496-4aae-8ac2-2382d24038e2). Multi-brand: brands ("platforms": PuranOjas, Hidden Stone, Cliptrovaa) -> social accounts.
Database docs (old studio/* docs were deleted):
- hs/state: brands[{id,name,tagline,color,logo,accounts[{id,platform,handle,url,windsor{connector,account},buffer,status,checked}]}], targets{accountId:{followers,views,program,reqs[]}}, sprint, seo[], last_scan, settings{sidebar,glass,slots}
- hs/metrics: accounts{accountId:{followers,views_total,posts,daily[],top[]}}, history[{date, accountId:{followers,views}}], updated_at
- hs/content: items[{id,brand,type,title,description,yt_title,yt_description,preview{type,url},cover,thumb,media_url,story_url,buffer_asset,platforms{platform:{status,at,url,buffer_id,views,error}}}]
Statuses: uploaded (green), scheduled (yellow), failed (red), ready (blue), script (purple, waiting for owner audio), none.
When a video is made or scheduled: add/update its item in hs/content (read first, write with ifVersion), upload a 720p preview with upload_asset and set preview/cover.
A daily scheduled task (8:13 AM IST) refreshes numbers, scans connections, syncs Buffer posts and writes the SEO check.
