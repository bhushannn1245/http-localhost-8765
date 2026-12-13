---
name: "mythology-puppet-video-style"
description: "Use when making, planning, prompting or reviewing Hindi mythology explainer videos in the wooden-puppet vector style, or when analysing new reference videos for it."
---

# Mythology Puppet Video Style Bible

The user (channel: PuranOjas) makes 9:16 vertical (1080x1920, 60fps), 60-90s Hindi-voiceover mythology explainer reels for a global audience. This skill is the learned style from their reference videos plus their standing corrections. Follow it exactly for every character sheet, frame prompt, shot list or review.

LANGUAGE RULE: the voice-over is Hindi, but EVERY on-screen text (name cards, labels, counters, scroll tags, end card) and EVERY caption, title, description and post text is in ENGLISH, so the content works outside India. Use English transliteration for names (Sri Ram, Sita, Janaka, Vishwamitra, Shiva Dhanush) and translate phrases (e.g. 'Jai Siya Ram' stays as a transliterated chant; 'Kya aap jaante the?' becomes 'Did you know?'). Hindi/Devanagari may appear only as a decorative mantra (Om) inside the animation - never as readable text.

CAPTION + TITLE RULE (strict): every title and caption is ONLY the English translation - YouTube title, YouTube description, Instagram/Facebook caption, Threads text, Snapchat caption, story text, thumbnail text. No Devanagari, no Hindi sentences, no Hinglish lines, no bilingual 'Hindi | English' titles. Translate the hook and the CTA too (e.g. 'Kya aap yeh jaante the? Comment karein' -> 'Did you know this? Tell us in the comments'). Names and chants stay as English transliteration (Sri Ram, Sita, Jai Siya Ram, Har Har Mahadev). Hashtags in English only. YouTube tags in English/transliteration only (e.g. 'shiv dhanush', 'vivah panchami') - no Devanagari. Before delivering, scan every SEO field: if any Devanagari character (U+0900-U+097F) is present, rewrite it in English.

ON-SCREEN CAPTION RULE (strict, v10): the ONLY text inside a video is the running story caption (section 4e) - the full voice-over translated into English, ALL CAPITALS, one line of 4-5 words at a time, in a safe place that never covers a face or the important action. No other titles, name cards, scroll labels, counters with words, 'Did you know?' cards or end-card text.

This skill grows over time: whenever the user shares new reference videos or gives a correction, run the Learning Workflow (bottom), then propose an update to this SKILL.md adding what was learned to the Learning Log and the relevant section.

## 0. Two sub-styles - pick ONE per video, never mix

| | Style A "Sticker puppet" (default) | Style B "Paper cutout" |
|---|---|---|
| Outline | Thick dark line + cream/white sticker border | Thin or none, shapes separated by colour |
| Colour | Saturated gold, orange, deep purple | Muted dusty mauve, dull saffron, grey-blue |
| Shading | Flat + clean light/dark split | Two-tone vertical split on every part (left light, right dark) like folded paper |
| Texture | Clean vector | Smoky paper-grain backgrounds, haze |
| Mood | Heroic, punchy | Dark, philosophical, eerie |

Ask the user which style if not stated; default to A.

## 1. Body construction (wooden puppet)

- Skin is varnished tan wood with a lighter highlight strip down one side, like a wooden mannequin.
- Limbs are separate tubes: upper arm thick, forearm thinner. Rotate only at joints, never bend.
- Joints: gold or dark bands at wrist, elbow, knee, ankle; rounded elbow/knee caps; square gold shoulder plates with ONE red gem.
- Torso: straight rectangle. Heroes get six-pack/pecs drawn with simple lines and a diagonal janeu thread.
- Head large (1/4 to 1/3 of height). Legs short, straight, slightly apart.
- Hands - only three types: (1) rectangle fist with 2-3 knuckle lines, (2) open blessing palm with 4 line-fingers + separate thumb, (3) grip around a weapon. No detailed fingers.
- Feet: short rounded blocks, flat darker soles, slightly turned out, no toes.
- Scale = power: rakshasas 1.5-2x hero height; gods large and centred.
- Dead/fallen: whole puppet flat on its side, stiff, limbs straight, like a dropped doll.
- Poses: front-facing stage poses - weapon raised, both arms up, namaste, seated meditation, pointing. Little twisting.

## 2. Face and eyes

- Eyes huge (~1/3 face width): white -> amber/brown iris with darker rim -> black pupil -> white shine dot top-left. Pupils move to look at what matters.
- EYES FULLY OPEN by default - never half-lidded/sleepy. Calm = fully open eyes + soft smile + gentle look direction. Closed eyes only when the story needs it (blind Dhritarashtra, meditation, fainting).
- BLINK ANIMATION (built into every character, automatic):
  - Each character blinks on its own rhythm: period 3.2-5.0 s, phase offset from character type + screen position, so no two blink together.
  - One blink = 0.19 s: upper lid sweeps DOWN in 60 ms (ease-out) -> fully closed 40 ms -> lifts UP in 90 ms (ease-in-out). Every 3rd blink is a quick double blink (second one 0.26 s later).
  - Lid = skin-coloured shape sweeping top-to-bottom over the eye, with a slightly curved dark lash line at its lower edge; the eye outline is hidden above the lid edge (no empty circles). Fully closed = downward curve with 3 small lashes.
  - Pupils keep their look direction under the lid. No blink for glowing/divine eyes, closed eyes (blind/meditating) or silhouettes.
  - Implementation: lib.CLOCK[0] = frame time; Char.draw sets pose['lid'] = blink_amount(t, seed) unless the pose fixes eyes/lid; eyes(..., lid=0..1).
- NO eyebrows. Emotion via lids, pupils, mouth, extras:
  - Calm/devotional: fully open eyes, soft smile, pupils toward the deity/partner
  - Shock: wide eyes, round O mouth
  - Strain/anger: gritted white teeth row
  - Fear: blue sweat drop on forehead
  - Evil/possessed: glowing red pupil-less eyes with red bloom
  - Crazy: tongue out, tears, wide grin
  - Confused: floating white ? and ! marks
- Forehead: red U tilak (Vishnu, Krishna, Hanuman); 3 lines + red dot (Shiva); glowing red mani (Ashwatthama).
- Face flat: small curved nose, simple mouth line, round gold earrings.

## 3. Character sheets

- Shiva: pale blue-white skin, tall brown tiered jata bun with light-blue Ganga stream curving out (white dots), crescent moon, rudraksha mala, green snake, orange tiger-skin with black stripes, trishul with damru and orange cloth.
- Vishnu: deep blue, four arms (conch, chakra, gada, lotus), tall cylindrical gold gem crown, yellow pitambar, multicolour bead garland, pink lotus base.
- Krishna: blue, short gold crown with peacock feather, yellow dhoti, colourful bead mala, friendly smile.
- Brahma: four heads (side faces peeking), white curly beard, dark tiered crown with gold spike, golden halo with leaf rays, holds ladle, red book, kamandal; pink lotus on green lily pad; white swan.
- Hanuman: red face, white heart-shaped mane, U tilak, gold cone crown with red gem, muscular chest, orange shorts, red belt, curled tail, gada with round ribbed head.
- Ravana: ten heads stacked in a pyramid, all red eyes and gold crowns, dark body; introduced as silhouette in palace window.
- Arjun: gold cone crown, gold breastplate with red medallion, white dhoti, quiver with peacock-colour fletching.
- Rakshasa (e.g. Dambhodbhav): green skin, black spiky flame mane, gold forehead band, tusks/fangs, gold plate armour with chakra emblem, red outline glow.
- Army: one grey-green soldier design, red waist cloth, raised sword, repeated in rows; or black silhouettes.
- Sages/people: hair bun, saffron or red cloth, simpler bodies.
- Ghost/spirit (Style B, Kali Purush): semi-transparent blue-grey body, purple torso, glowing lavender outline, thin-line spiky hair, red glowing eyes.
- Crowns (mukut) generally: tall gold cone or tiered stupa, single red centre gem, row of small dots on base band.
- Clothing: flat dhotis (saffron/red/white/yellow), orange sash, red belt; no fabric folds.

## 4. Backgrounds (parallax layers)

Back to front: sky gradient -> stars -> moon -> clouds -> mountains -> trees -> ground; each layer drifts at different speed.

- Moon: big cream circle with crater dots.
- Clouds: puffy lavender/pink/blue with SPIRAL CURL LINES inside (signature).
- Mountains: two-tone faceted triangles with snowcaps, pines, frozen oval lake, snowfall.
- Palace: gold onion domes, gold Greek-key (meander) borders on purple walls, glowing orange arched windows, balconies, chariots with big gold wheels.
- Temple ghat (B): nagara shikhara spires, orange flags, floating diyas, steps.
- Scripture room: brown wall, golden arched windows, diyas, open book with Devanagari text, gold meander strips top and bottom.
- Cosmic: pink spiral galaxies, Earth, giant sun with rotating rays, glowing red lava cracks in dark ground.
- Every frame: vignette + floating dust/sparkle particles.

## 4b. User's standing production rules (2026-12-11)

- Shorts only 9:16, 1080x1920, 60fps, MP4, 60-90s. Long YouTube video weekly: 16:9, 60fps, 10-12 min.
- background music by mood (engine/music.py) under the voice, plus SFX. Only sound effects, low volume (~13 dB under voice): whoosh on scene change, low boom on reveals, chimes/sparkle on glows, pops on medallions, thuds/cracks on impacts.
- Glow BEHIND characters (soft aura + layered glow outline stroke drawn before the character), never additive glow on top (washes characters out).
- NO multiple spotlights / sunburst rays. Highlight with glow stroke instead.
- Never change the voice-over audio; build the video to the audio.
- Script: hook in first line, end with a question + CTA (comment / Jai Siya Ram / Har Har Mahadev / Jai Shri Ram). True, scripture-sourced facts only; cite the source in the description.
- Never repeat a topic (check the Topic ledger in the Content panchang calendar artifact).
- Voice: ElevenLabs "Viraj - Rich, Confident and Expressive" (voice_id 3AMU7jXQuQa3oRvRqUmb), model eleven_v4, 2 takes, pick the better one; use credits carefully (~500 credits per 85s take).
- Every upload: turn ON each platform's AI-content setting (YouTube 'Altered or synthetic content', Instagram 'AI info' / is_ai_generated, Facebook 'AI info'). Do NOT write 'AI-generated' or any disclaimer text in titles, descriptions or captions (user rule 2026-12-12).
- NO DATES IN VIDEOS (user rule): never show a date, day, month or year on screen - no date cards, no '14 December', no calendar plaques, no Hindu month/tithi labels (e.g. 'Margashirsha Shukla Panchami'), no 'this year it falls on...'. Keep the script's voice-over date-free too, so videos stay evergreen and can be reposted any year. A festival may be named without its date (e.g. 'This is why we celebrate Vivah Panchami'). Replace a date card with an evergreen festival card (festival name + a blessing line, e.g. 'Vivah Panchami - The divine wedding of Sri Ram and Sita'). Dates may still be used for planning and scheduling outside the video.
- All on-screen text + all captions/titles/descriptions in ENGLISH only - translated, never Hindi or Hinglish (see Language rule + Caption and title rule at top).

## 4b2. Composition: centred and full frame (user rule)

- Main characters sit in the visual CENTRE of the 9:16 frame: their mid-body at about 55% of screen height. Keep the top ~17% of the frame calm and clear (no faces, crowns, raised hands, bright windows right behind the text) - it is the caption band (section 4e). Never parked at the very bottom with empty sky above, never cut off at the top.
- Frame the camera on the action (zoom ~1.1-1.2, camera centre on the characters' mid-body), not on the background.
- Use ALL the space with extra characters, in 3 depth layers:
  1. Back row (scale ~0.4-0.55, behind the action, softened with a depth-fog gradient): courtiers, guards with spears, maids holding diyas, townspeople, sages, other kings, hosts of devas/asuras.
  2. Main action (scale 0.8-1.0) with soft glow + glow stroke.
  3. Front row (bottom edge, scale ~0.78, partly cropped): audience silhouettes with a soft gold/lavender rim, like over-the-shoulder spectators. Keep them low; they must never cover the main characters' faces or hands.
- Every scene names its crowd: court = courtiers + guards + maid with lamp; city gate = townspeople with namaste + lamps + gate guards; wedding = priest at the fire + family (Janaka, Vishwamitra) + maids; miracle moment = witnesses reacting (wide eyes, O mouth); ending = celebrating silhouettes raising hands.
- Extras blink, breathe and look toward the action (pupils), but stay simpler and dimmer than the heroes.
- Overlays like medallion lists and title cards are drawn in screen space (outside the camera) so camera framing never pushes them off-screen.

## 4c. Granth scroll tags (posters and thumbnails only)

Inside videos there are NO name tags, labels or title scrolls any more (v10: the story caption is the only text). Use granth scrolls only on covers, thumbnails and story posters. On those, every label is a small granth scroll:
- Paper: soft lemon (#F8EFB8) with visible handmade-paper texture (fine grain + short fibres + faint age spots), slight wave on top/bottom edges, thin terracotta (#B5532A) rule line near top and bottom like a granth page, darker roll-shading next to each rod.
- Wooden rods at BOTH sides: vertical turned-wood cylinders (dark-to-light-to-dark brown gradient, highlight strip), round gold knobs top and bottom with a white specular dot, thin dark outline.
- Ink: dark brown (#4A2A12) serif English text, centred; soft drop shadow under the whole scroll; faint gold glow behind.
- Animation: pop (scale overshoot) + UNROLL from the centre outward (rods slide apart, paper reveals, text fades in clipped to the paper). Optional tiny paper-rustle SFX.
- Medallions keep their gold ring but their caption tag below becomes a mini scroll.

## 4e. Story captions - the only text in the video (user rule v10, learned from the Jagannath reference)

- Content: the FULL voice-over story, translated into natural English (not Hinglish, not word-for-word), every spoken phrase captioned, start to end, including the hook and the CTA line (e.g. 'DID YOU KNOW THIS? JAI SIYA RAM!').
- Line length: ONE centred line of 4-5 words (3 or 6 only when a phrase can't split well). Break after punctuation where possible; never end a line on a weak word (the, of, and, to, with, his...); no 1-2 word orphan lines.
- Letters: EVERYTHING IN CAPITALS. Font Cinzel Bold (classical serif), about 3.25% of frame height (62 px at 1920); shrink only if the line is wider than 86% of the frame.
- Shadow: VERY LIGHT - a faint, tight drop shadow (22% opacity, blur ~6% of font size) and a barely-there dark halo (~16% opacity). No box, no banner, no heavy shadow.
- Colour: cream #F3ECDE. Names of gods, people, places and sacred things (SRI RAM, SHIVA, JAGANNATH, PURI, BRAHMA PADARTHA) in soft teal #99D9C4, with a gentle glow.
- Animation: line fades in (0.18 s) while rising ~8 px; words light up one by one as the voice reaches them - upcoming words dim (about 50% opacity, greyed), spoken words full bright; line fades out in ~0.1 s as the next one fades in. Timing comes from the aligner's phrase times split by word count.
- SAFE PLACE: default band = centre of text at ~11.8% of frame height (top, below the phone status bar, above heads and crowns). If a scene needs the top for a face, crown, raised weapon or key action, move that scene's captions to the low band at ~70.5% (above the Reels/Shorts bottom UI) - never on a face, never on hands/weapons doing the action, never in the bottom 22% or the right-edge button column. Automatic check: busy_top() edge test on the top band; if busy, use 'low'. Keep the background behind the caption band calm (no bright windows directly behind the words) since the shadow is very light.
- No other on-screen text at all: no title cards, scroll name tags, medallion captions, counter words, 'Did you know?' or 'Comment below' cards, festival cards with text. Visual-only symbols (Om) stay minimal.
- v11 LOOK (user rule 2026-12-12): the caption line sits on a lemon-yellow textured paper scroll ('gatha' scroll, torn edges, double brown border, wooden rollers both ends) that unrolls at the start and rolls up at the very end. Text is Cinzel Bold in DARK BROWN (poster colour), not white. Colour follows the voice: upcoming words faded brown, the word being spoken deep red, spoken words dark brown, god/place names stay deep red. No dark halo needed.
- Implementation: captions_scroll.py (v11, default) - build_lines(segments, names) + caption_layer(t, lines, W, H, total, safe); captions.py kept for timing/line splitting; composited last, in screen space (after camera and transitions), font file fonts/Cinzel.ttf (OFL).

## 4d. Extra effects and details (use 2-3 per scene, never clutter)

- Shine sweep: one light sweep across crowns and gold props when they appear (masked to the shape, not a box).
- Natural blinks + pupils tracking the action.
- Incense smoke wisps beside diyas; tiny drifting embers near fire kund.
- Falling marigold/rose petals for wedding/devotional scenes.
- Lightning crackle + blue-white glow for Shiva's power; gold triangle shards and shockwave rings on impacts; camera shake 0.3-0.5 s.
- Dust puff when characters land or heavy objects move; rumble SFX under heavy pulls.
- Count-up numbers (0 -> 5000) for big facts; red stamp X for failures.
- Sub-beat timing: put each visual beat on the exact word (use silence-gap sub-phrases from the aligner).

## 5. Colour and light

Palette: night base #24173D, #0C0516, #3D3462; drama maroon #2C101C, #5B2527, red-orange #BF4C2A; gold #E4AF5A, #AB8765; cream #F0E0B9; cool #5C6A9A, #A9AABC.
Mood per beat: palace = purple night; battle = red-orange; tapasya = cool blue snow; revelation = gold sunburst. One dominant colour per scene.

- Gold rim light on the side facing moon/sun/halo.
- Bloom 2-3x object size on glowing items (astras, chakra, eyes, windows, diyas).
- Glow meaning: gold = divine, red = evil, white-blue = Shiva power, violet = magic/mystery.
- Gods: thin gold halo ring, radiating rays, lotus or cloud base.
- Dust clouds: beige cel-shaded puffs, darker underside.
- Spotlight beams from above for revelations.

## 6. Motion (measured)

- Smooth 30fps; only 1-3% held frames. Something always moves: slow camera push, breathing bob, particles.
- Cutout rig: rigid parts rotate at joints with ease-in/out.
- Jump: ~5-frame crouch anticipation -> launch arms up -> afterimage trail -> camera whip-tilts with him into next scene.
- Crash zoom: full body to close-up in ~8 frames, ease-out.
- Punch to camera: giant fist pops toward lens + white radial speed lines + white flash (~5 frames, fade ~15) + echo trail.
- Shadow-to-colour reveal: dark silhouettes in fog, colour fills in over ~10 frames.
- Pop-in: scale from 0 with small overshoot.
- Camera: constant slow push-in, gallery pans, shake on impact, focus pulls (blurred foreground).
- Transitions: never hard cuts. Use the signature transition library (section 6b); a plain 0.25 s dissolve only between two calm beats.

## 6b. Signature transitions (pick by story beat; vary them, never the same one twice in a row)

| Name | Look | Use for | Length | SFX |
|---|---|---|---|---|
| Granth scroll wipe | carved wooden rod with gold knobs rolls across, lemon paper curl behind it unrolls the next scene | new place / new chapter / arrival | 0.55 s | soft paper rustle + whoosh |
| Sudarshan chakra iris | spinning serrated gold chakra opens a circle onto the next scene, gold glow on the ring | divine power, reveal of a weapon/deity, festival card | 0.6 s | metallic whirr + chime |
| Paper burn | old frame burns away like a manuscript, orange ember edge, charred rim | going back in time, flashback, ending/CTA | 0.7 s | crackle |
| Granth page turn | diagonal fold sweeps across, lemon page back + shadow | scripture proof, 'it is written', next step of a list | 0.6 s | page flip |
| Divine bloom | golden light swells to a gold peak, new scene appears inside it | birth/appearance (Sita from the earth), blessing, boon | 0.5 s | sparkle |
| Whip zoom | crash-zoom with radial motion streaks + brief white peak | action, attempt, sudden twist, 'and then...' | 0.35 s | fast whoosh |
| Lightning split | white-blue bolt cracks the screen, halves slide apart | Shiva power, thunder, conflict, failure | 0.5 s | thunder crack |
| Petal shower | marigold/rose petals sweep across, scene changes behind them | wedding, celebration, festival, devotion | 0.7 s | bells |

Rules: change on the first syllable of the new voice line (start transition ~0.1 s before). Keep the transition inside the 9:16 frame; no text covered for more than 0.3 s. Implementation: transitions.py (A, B, p, t) -> frame, wired per scene via TRANS_IN in the renderer.

## 7. Motion-graphics toolkit

Shockwave rings (white/gold); astra laser beams; lightning crackle on chakra/trishul and sky bolts; Devanagari bija mantras orbiting chakra (om, hreem, kleem, shreem); gold triangle shards on armour break; spark bursts; fire walls; spiral vortex lines; big gold counters (1000, 500, 1000 VARSH); dot progress rows; coloured dots crossed out one by one; gold serif name card at top; Devanagari numerals as list markers; gold plaque (e.g. mahabharat); gold medallions with mini granth-scroll captions; granth scroll label tags (section 4c); gold picture-frame galleries; book page flips with magnifier; neon red strings from sense icons to heads (B); red neon stick figures (B); black fear orb (B); floating ? ! reaction marks.

## 8. Edit rhythm and audio

- New visual every 1.5-3s, changing exactly on voice phrase starts.
- Voice starts at ~0.4s, no intro/logo; ends on last word at 50-55s.
- ~-14 LUFS, voice over continuous music bed, ~0.3s phrase gaps, whooshes/hits on transitions.
- Story beats: (1) hook question as silhouette, (2) hero/deity reveal, (3) scripture proof (book/frame/plaque, no readable text), (4) power demo with VFX, (5) conflict with visual counter/progress, (6) twist, (7) hero silhouette with glowing eyes against giant sun/moon. All words come only from the running story caption (section 4e).

## 9. Base image prompt (Style A)

Flat 2D vector illustration, Indian mythology explainer, wooden jointed puppet character: varnished tan-wood skin with highlight strip, tube limbs with gold joint bands at wrist, elbow, knee and ankle, square gold shoulder plates with a single red gem, blocky rounded feet, simple fist or four-line open palm. Large head, huge round eyes (white, amber iris, black pupil, white shine dot top-left), no eyebrows, tilak on forehead. Thick dark outline plus a cream sticker border. Flat colours with two-tone light/dark split, gold rim light. Background layers: deep purple night sky, stars, cratered full moon, puffy clouds with spiral curl lines, golden onion-dome palace with Greek-key gold borders and glowing orange arched windows. Soft gold bloom, floating dust particles, vignette. 9:16 vertical, centered front-facing stage pose, no text, no strings, no white or black puppet lines.

Add per character: the section 3 sheet. Rakshasa add: green skin, spiky black flame hair, glowing red pupil-less eyes, fangs, red rim glow. God add: thin gold halo ring, radiating rays, lotus/cloud base.

## Learning Workflow (for new reference videos)

1. Specs: `ffprobe` duration, resolution, fps.
2. Dense frames: `ffmpeg -i IN -vf "fps=2/3,scale=300:-1,drawtext=text='%{pts\:hms}':x=5:y=5:fontsize=18:fontcolor=white:box=1:boxcolor=black,tile=6x2" sheet_%02d.jpg` and view every sheet.
3. Close-ups: crop faces, hands, feet, crowns at full res.
4. Motion: tile every frame for 1s of key actions (`-ss T -vf scale=180:-1,tile=10x3`); held-frame % via `signalstats` YDIF < 0.3.
5. Cuts: `select='gt(scene,0.25)'` count; palette via k-means on sheets; audio via `ebur128` and spectrogram.
6. Compare against this bible; list NEW details and CONTRADICTIONS.
7. Propose an updated SKILL.md: merge new details into sections and add a dated Learning Log line.

## Pipeline notes

- Renderer: Python + cairocffi puppet rig (Char classes, two-pass sticker border), PIL+raqm for Devanagari text (FreeSerif Bold), OpenCV glow layer at quarter res, 1.5x supersample for 1080x1920, ffmpeg pipe. Render in 2 parallel halves.
- Align scenes to audio without ASR: split script into paragraphs, detect silences, DP-match paragraph boundaries to long pauses near the char-share expected time; '...' pauses give sub-beats for in-scene timing.
- Story captions (captions.py, Cinzel, all capitals) are composited last in screen space (after camera zoom and transitions) so they never crop or move with the scene. Every scene declares cap_safe='top' or 'low'.
- Deliverables per reel: MP4, Shorts cover 1080x1920, 2 story posters, SEO pack (YT title <=100 chars, description with source + AI disclosure + exactly 5 hashtags, YT tags <=500 chars, IG/FB caption with 5 hashtags, Threads, Snapchat) - ALL IN ENGLISH ONLY: translated titles and captions, English hashtags, English/transliterated tags; zero Devanagari in any field.
- Uploads via Windsor.ai need a PUBLIC direct video URL. YouTube supports publish_at scheduling (AI label set manually in Studio); Instagram Reels post instantly (is_ai_generated=true); Facebook Reels cannot be scheduled via API; Threads image/text only; Snapchat has no connector.
- Peak posting (India, IST): reels 7:30 PM weekdays (8:30 PM Sat), 1 PM secondary, 7:30 AM test slot; long video Sat/Sun 10-11 AM.

## Learning Log

- 2026-12-12 (v12.1): user did not like the first synth beds - music is now real-instrument orchestral-Indian scores (engine/music_scores.py) at LOW volume (~15 dB under the voice). No ElevenLabs for music.
- 2026-12-12 (v12): user rule - BACKGROUND MUSIC ON in every Short and long video, chosen by the story mood per scene (Rahasya mystic / Veer heroic / Bhakti devotional, engine/music.py), crossfaded 1.5 s, ~15 dB under the voice (low volume) and ducked further while the voice speaks. Original procedural music only (no downloaded tracks - copyright). Voice-over stays unchanged. Replaces the old 'no music, SFX + background music by mood' rule.
- 2026-12-12 (v11.1): user approved the Hanuman v2 reel; from next time keep the power glow a little lower (power_aura at ~70% of the v2 level, GLOW_LEVEL = 0.7; softer hero aura too).
- 2026-12-12 (v11): user feedback on the Hanuman reel - (1) no dark moment at the end: last scenes bright and in full colour, no silhouette finale, no fade to black; (2) flight pose like a classic Hanuman painting: body horizontal, head upright looking ahead, one arm stretched forward, gada resting on the shoulder, legs trailing, tail arching up behind, scarves streaming, a bright full disc behind him as a halo (fly.py); (3) captions on a lemon-yellow textured scroll in dark brown with spoken-word colour change (captions_scroll.py); (4) more detail, never an empty screen (birds, clouds, mountains, pines, flowers, butterflies, lotus pond, crowds in colour); (5) power glow on every power moment: flame aura, rotating energy rings, orbit sparks (fx.power_aura); (6) new transitions: golden ring reveal, white flash pop, whip pan, magic dissolve (gold / violet edge).
- 2026-12-12 (v10): user reference (Jagannath heart video) - captions are the ONLY on-screen text: full story translated into English, ALL CAPITALS, one centred line of 4-5 words, Cinzel Bold ~62 px, cream with teal names, very light shadow (user asked twice to reduce it), word-by-word light-up (dim upcoming words), soft fade/rise, safe band at the top (~12% height) or low band (~70%) when the top is busy, never on faces or key action. Removed title cards, scroll name tags and end-card text from videos (scrolls stay on posters/thumbnails). Added captions.py + Cinzel font.

- 2026-12-11 (v9): user rule - no date/month/year or tithi text in videos (on screen or in the voice-over script); evergreen festival card instead of a date card.
- 2026-12-11 (v8): user rule - characters centred vertically, frames filled with extra characters in 3 depth layers (back row with fog, main action, front-row audience silhouettes); camera framed on the action; overlays in screen space.
- 2026-12-11 (v7): user rule - captions and titles must be ONLY the English translation (no Hindi, no Hinglish, no Devanagari anywhere in SEO fields, tags included); added a Devanagari scan check before delivery.
- 2026-12-11 (v6): added 8 signature transitions (scroll wipe, chakra iris, paper burn, page turn, divine bloom, whip zoom, lightning split, petal shower) with story-beat mapping and SFX pairing; wired into renderer.
- 2026-12-11 (v5): added automatic per-character eyelid blink animation (sweep down / hold / lift, double blink every 3rd), verified frame by frame; fixed outline-above-lid artefact.
- 2026-12-11 (v4): user correction - all on-screen text and captions in English (Hindi voice only) for a global audience; eyes fully open, never half-lidded, with natural blinks; red ribbon/pill tags replaced by granth scrolls (wooden rods both sides, soft lemon textured paper, unroll animation); add extra detail effects (shine sweep, incense, petals, embers, sub-beat timing).

- 2026-12-11 (v2/v3): user wants SFX-only audio, glow behind characters, glow strokes not rays, 60fps 1080p, Viraj voice. Added Ramayana cast (Prince/Ram shyam-blue, Princess/Sita saree+braid+tiara+nath, Janak, Rakshas), Shiv dhanush prop with snap animation, iron 8-wheel chest, mandap, fire kund, varmala (drape at neck y=-262, not over face).

- 2026-12-11: Built from 4 references (Pashupatastra/Brahmastra/Sudarshan comparison; Hanuman yuddh-shaili; Dambhodbhav -> Karna; Kali Purush and Brahma). Found two sub-styles (A sticker puppet, B paper cutout). Measured 30fps smooth motion, 1.5-3s visual changes, soft transitions.
- Earlier reference: Jagannath heart / Brahma Padartha video - same puppet-cutout family, warm glow, no visible strings.
- 2026-12-13: owner rule - no posters at all; stories = video cuts only.
