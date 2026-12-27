# Hidden Stone Autopost – Privacy Policy

Last updated: 27 December 2026

Hidden Stone Autopost is a private tool used only by its owner, Bhushan Sonawane, to upload the
owner's own videos to the owner's own YouTube channel (PuranOjas), Instagram account, Facebook Page
and Threads account, and to read those accounts' own view and follower numbers.

## YouTube API Services

This tool uses YouTube API Services. By using it, you agree to be bound by the
[YouTube Terms of Service](https://www.youtube.com/t/terms).
The [Google Privacy Policy](https://policies.google.com/privacy) applies to data handled through
YouTube API Services.

## What data we access and why

- Upload: the owner's own video files, titles, descriptions, tags and category (videos.insert).
- Read: the owner's own channel statistics, video list and view counts (channels.list,
  playlistItems.list, videos.list), shown only on the owner's private dashboard.
- We do not access, collect or store any data about other YouTube users or channels.

## How data is stored and shared

- The access key (OAuth refresh token) is stored only as an encrypted GitHub Actions secret.
- The tool keeps only the owner's own video IDs, links and view counts in this repository.
- No data is sold, shared with third parties or used for advertising.
- No cookies or tracking are used.

## Data retention and deletion

- Stored channel numbers are kept for at most 90 days and are then deleted or refreshed.
- To delete all stored data, the owner deletes the files in `autopost/metrics` and
  `autopost/status` and removes the GitHub secret. This takes effect at once.
- Access can be revoked at any time from
  [Google Account permissions](https://myaccount.google.com/permissions).
  After revocation the tool can no longer access the YouTube account, and stored data is deleted
  within 7 days.

## Terms of use

See the [Terms of Service](TERMS.md). The tool is provided as is, for the owner's own use only.
It has no other users.

## Contact

bhushan1998hiddenstone@gmail.com
