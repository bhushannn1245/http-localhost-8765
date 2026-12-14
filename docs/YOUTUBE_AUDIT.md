# YouTube API Services audit - answers to paste

Form: YouTube API Services - Audit and Quota Extension Form (https://support.google.com/youtube/contact/yt_api_form).
Why: uploads from an unverified API project are locked private (no appeal). Passing this audit lets our own
system post public Shorts, so Buffer is no longer needed for YouTube.

Submit it while signed in with the Google account that owns the Google Cloud project "hidden-stone-autopost".

## Your details
- Name / organization: Bhushan Sonawane (individual creator; brands PuranOjas, Hidden Stone, Cliptrovaa)
- Country: India
- Contact email: the Google account email that owns the project
- Website: https://github.com/bhushannn1245/http-localhost-8765
- Privacy policy: https://github.com/bhushannn1245/http-localhost-8765/blob/main/docs/PRIVACY.md

## Project
- Google Cloud project ID: hidden-stone-autopost
- Project number: the number shown next to the project ID on the Google Cloud dashboard (also the first part of the OAuth client ID, 650274528492)
- API client name: Hidden Stone Autopost
- Type: internal tool (not offered to other users or the public)

## How the API client is used (copy this)
Hidden Stone Autopost is a private publishing tool used only by me to manage my own YouTube channels
(PuranOjas and my other brand channels, all owned by my Google account). It:
1. uploads original Shorts that I create (Hindi mythology stories) at the time I choose (videos.insert),
   with the title, description, tags, category and the altered/synthetic-content flag set correctly;
2. reads my own channels' statistics and my own videos' view counts for my private dashboard
   (channels.list, playlistItems.list, videos.list);
3. updates the title, description and tags of my own videos when I improve them (videos.update).
It never accesses other people's channels or data, has no other users, does not download or
redistribute YouTube content, and does not use YouTube data for advertising.
Authorization: standard OAuth 2.0 (desktop client); the refresh token is stored only as an encrypted
GitHub Actions secret. Scopes: youtube.upload, youtube.readonly, youtube.force-ssl.

## Quota
- Default quota is enough (up to about 6 uploads a day across my channels). No extension needed now.

## If they ask for a demo / screencast
Record a short screen video: the dashboard (https://claude.ai/artifact/7J6M31VoPfUNiT56Jte9Nh) showing
Contents -> a scheduled Short -> Settings -> Autopost (accounts, queue), then the GitHub Actions run that
uploads it, then the video on YouTube Studio.
