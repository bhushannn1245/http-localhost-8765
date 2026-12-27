# Hidden Stone Autopost · PuranOjas Studio

[![Uses YouTube API Services](https://img.shields.io/badge/Uses-YouTube%20API%20Services-FF0000?logo=youtube&logoColor=white)](https://developers.google.com/youtube)

**[Privacy Policy](docs/PRIVACY.md)** · **[Terms of Service](docs/TERMS.md)** · [YouTube Terms of Service](https://www.youtube.com/t/terms) · [Google Privacy Policy](https://policies.google.com/privacy)

Private tool used only by the owner to upload his own videos to his own YouTube channel (PuranOjas)
and read his own channel's numbers.

---

## PuranOjas Studio

Engine and assets for the PuranOjas Hindi mythology channel.

- `engine/` puppet-style renderer (cairo), English story captions (Cinzel, all caps), signature transitions, audio aligner, SFX
- `episodes/` one folder per video: Hindi script, timing, scenes, English SEO pack
- `studio/` PuranOjas Studio website (schedule, content editor, analysis, growth, monetization)
- Finished videos are published as GitHub Release files so YouTube, Instagram and Facebook can fetch them by link.

- `autopost/` posts queued videos through the official Instagram, Facebook, Threads and YouTube APIs for any number of accounts (GitHub Actions, every 15 min). Setup: `docs/AUTOPOST_SETUP.md`.
