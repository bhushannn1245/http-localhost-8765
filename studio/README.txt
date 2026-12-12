PuranOjas Studio - your local content website
=============================================

START
1. Double-click "Start PuranOjas Studio.bat".
   It opens http://localhost:8765 in your browser. Keep the black window open.
   (Needs Python 3 - free from python.org. Tick "Add Python to PATH" when installing.)
2. No Python? Double-click index.html. Everything works, but edits are saved
   only inside that browser and "Refresh data" is off.

LIVE NUMBERS (optional)
1. Copy config.example.json and rename the copy to config.json.
2. Paste your Windsor.ai API key into it (Windsor.ai account > API key).
3. Press "Refresh data" in the site. Each refresh also adds a point to the Growth chart.
   config.json stays on your computer; the site never shows it to the browser.

PAGES
Home          today's posts, what's next, pipeline by stage
Dashboard     followers, views, top Shorts and Reels
Schedule      month calendar; click a day to add, a post to edit
Content editor  every post with title, captions, SEO, tags, stage, AI label
Analysis      which deities/themes and hooks work best
Growth        follower goals and growth over time
Monetization  YouTube Partner Program progress, platform rules, checklist
Topics        used topics (never repeat) and a new-idea checker
Connections   which accounts are linked
Settings      daily targets, backup download / load

FILES
data/content.js    your posts, topics, goals (saved by the site)
data/snapshot.js   the latest numbers
data/backups/      last 50 versions of content.js
