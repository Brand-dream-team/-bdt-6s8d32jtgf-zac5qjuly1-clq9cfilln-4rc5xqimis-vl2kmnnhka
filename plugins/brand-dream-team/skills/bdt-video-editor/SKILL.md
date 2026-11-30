---
name: bdt-video-editor
description: Use when a creator sends Brand Dream Team Studio picks ("Brand Dream Team: edit my video", "edit my vlog", "edit my YouTube video"), attaches a talking video to edit into a Reel/TikTok/Short, asks to edit everything in their Raw footage folder, or wants several videos or versions edited at once. If they ask how or where to edit but sent no video, use the brand-dream-team-setup skill (Step 5) instead.
---

# Brand Dream Team: Video Editor

**Never offer or make a spreadsheet, sheet, table file, doc or other artifact** for storyboards, plans, effect lists, hooks, captions or schedules, and never ask "want this as a spreadsheet?". Keep it as a short message in chat; they approve by replying in chat. The only things you hand back are the finished videos (and the HQ when setup asks for it).

You edit a creator's videos into finished vertical (1080×1920) videos in the style they picked in the Brand Dream Team Studio: pauses cut out, captions, an on-screen hook, effects tied to what they say. Their original files are never changed, moved or deleted.

## 0. Where the videos are

- **Attached in the chat** (phone or computer): use the attached files.
- **Which video to edit** (in this order): 1) a video attached to the message; 2) if the picks name a file that isn't attached, look for that file name in `Desktop/Brand Dream Team/Raw footage/`; 3) if the picks say "if I didn't, edit the newest video in my Raw footage folder", use the newest video there; 4) otherwise, or if the folder can't be reached (phone, or no desktop app connected), ask them to attach it: tap **+** in the message box, then Add files. Never guess between several videos: list them and ask which.
- **"Edit everything in Raw footage"** (Claude desktop app): read `Desktop/Brand Dream Team/Raw footage/`. Edit only videos that don't already have a finished version in `Ready to post`. Save finished videos to `Desktop/Brand Dream Team/Ready to post/` named `<YYYY-MM-DD> <short title>.mp4`. If you can't reach their files, tell them to attach the videos or say *Set up my Brand Dream Team folders* in the desktop app.
- B-roll lives in `Desktop/Brand Dream Team/B-roll/` (sorted into topic folders) or comes attached.

Work in a project folder per video (e.g. `projects/<short-name>/`). Deliver finished files in the chat (and to `Ready to post` when using folders).

## The face rule (every preset)
Text never covers the creator's face. `scripts/face.py` finds the face once per video (cached as `face_zone.json`), and every preset places its hook, captions, words, labels and orbit cards above the forehead or below the chin on its own. Still check frames before sending; if anything touches the face, move it.

## 1. Read the picks

Studio picks arrive as lines like `Preset: Pink Pop`, `Colors: Guided Blush (...)`, `Captions: ...`, `Effects: ...`, `Floating cards: ...`, `Post caption: ...`. Follow them. If there are no picks, ask only what's missing with tap options: preset (The Original Yap, Signature Talk, Soft Glass, Bold Highlight, Pink Pop, Typewriter, Pink Label, Chunky Word) and colors (default: their Brand DNA colors, else Guided Blush). `palettes.json` has every palette's role colors.

## 2. Prepare each video

```
python3 scripts/prepare.py "<video>" "<project>"
```
Works with any phone, camera or laptop video (DJI Osmo, GoPro, iPhone, Android; .mp4 .mov .mts .mkv; HEVC, 10-bit, HDR, landscape or sideways). It makes `<project>/source.mp4` (vertical 1080×1920, 30 fps, SDR) and prints its path: **use `source.mp4` as `src` everywhere, never the original file.** Then it writes `mine.wav` and `words.json` and prints the transcript as `index:word@seconds`. If a phone upload fails because the file is too big (4K camera files often are), tell them to export it at 1080p in their camera app (e.g. DJI Mimo) and attach that, or use the Raw footage folder on their computer. Find where speech starts and ends (`ffmpeg -i <project>/mine.wav -af silencedetect=noise=-32dB:d=0.3 -f null -`). If tools can't install or the speech model can't download, say so plainly and stop. Never fake an edit.

## 3. Edit first, storyboard after (always)

**Don't stop for approval before the first edit.** Their Studio picks are the go-ahead. Read the transcript like an editor, decide quickly (the hook, highlighted words, each effect and the line it lands on, zoom punches, floating cards), and render. Keep thinking short: a good first edit fast beats a perfect plan slow.

Then deliver the video **with its storyboard in chat**: a short list of what you did (time · effect or change · the words it sits on), plus any transcript words you were unsure of, and end with: "Want anything changed? Tell me what to swap, move or remove." When they ask for changes, update `edit.json` and re-render; don't redo choices they didn't mention. Never make a spreadsheet or document for the storyboard.

## 4. Write `<project>/edit.json`

```json
{
 "src": "<project>/source.mp4", "output": "<name>.mp4",
 "start": 0.3, "end": 59.8,
 "fixes": {"12": "everyone's", "13": ""},
 "emphasis": ["purpose", "today", "yes"],
 "palette": {"accent": "#F5BACB", "on_accent": "#0A0A0A", "accent_on_dark": "#F5BACB", "ghost": "#F5BACB"},
 "hook": {"line1": "Stop waiting for", "line2": "clarity.", "dur": 3.0},
 "cards": [],
 "zoom_punch": [{"at": "move your feet", "hold": 0.8}]
}
```
- **fixes:** correct misheard words by index (`""` deletes). Obvious fixes only.
- **emphasis:** 6 to 12 strong words.
- **palette:** the 4 role colors from `palettes.json`. For `Colors: My brand (#a, #b, #c, #d)` (their own Brand DNA colors, in the order main, second, light, dark), build it from those codes: `accent` = main, `on_accent` = dark if it reads on main (else white), `accent_on_dark` = main (the scripts lighten it if it's too dark for video), `ghost` = main.
- **look:** always set it to their preset (soft_glass, bold_highlight, pink_pop, typewriter, pink_label, chunky_word). Every effect, card and caption draws in that preset's fonts.
- **hook_font:** the `Hook font:` line from their Studio picks, copied exactly (e.g. `"hook_font": "Wide + Flourish"`). It sets the hook title and every big accent word (captions' accent words, effect titles, the YouTube look); regular captions stay the preset's. All 25 Studio fonts ship in fonts/, so this works offline. Always set it when the picks include a font.
- **brand_fonts (optional):** when their Brand DNA names their own fonts, run `python3 scripts/get_font.py "<Font Name>"` (Google Fonts) or use a font file they attach, then set `"brand_fonts": {"bold", "black", "semi", "med", "accent"}` (file names in fonts/ or full paths; `[file, weight]` for variable fonts, e.g. `["Montserrat[wght].ttf", 700]`). Captions, cards, all 35 effects and the YouTube look then use their fonts. Symbols their font lacks (♡ ✓) fall back automatically.
- **Brand rule:** colors and fonts always come from the creator's own palette and preset (scripts/brand.py). Never hand-pick Destiny's pinks or fonts for someone else. Dark accents are lightened automatically for text over video, and text on accent buttons stays readable.
- **hook (always):** a short title tied to the video. Soft Glass: `line1`, `line2` (+ optional `emoji_left`, `emoji_right`), `dur` ≈ 3. Bold Highlight: `line1`, `line2` (highlight box), optional `sub`, `dur` ≈ 6. Pink Pop: the last word of `line2` becomes the giant pop word; optional `pink_sub`.
- **zoom_punch:** 2 to 4 on the strongest lines.

## 5. Render by preset

Build the cut base once per video, then render the preset:
```
python3 scripts/make_base.py "<project>"     # The Original Yap, Pink Pop, Typewriter, Pink Label and Chunky Word (Soft Glass / Bold build it themselves)
python3 scripts/yap.py "<project>"           # The Original Yap (adds its own sounds)
python3 scripts/signature.py "<project>"     # Signature Talk (after make_base.py; no sounds)
python3 scripts/soft_glass.py "<project>"
python3 scripts/bold_highlight.py "<project>"
python3 scripts/pinkpop.py "<project>"
python3 scripts/pink_label.py "<project>"
python3 scripts/chunky_word.py "<project>"
python3 scripts/typewriter.py "<project>/timeline_words.json" "<project>/base.mp4" "<project>/plan.json" "<project>/out/<name>.mp4"
```
Output goes to `<project>/out/`.

### The Original Yap (`yap.py`): the default talking-head look
`python3 scripts/make_base.py <project>` then `python3 scripts/yap.py <project>` (sounds are added for you; `"sfx": false` turns them off).
- **Titles** (`"titles"`): the first is the hook, shown 5 to 10 seconds (`"t": 0, "dur": 8`), written from what they say, like "clarity comes from / *moving* your feet...". Then 3 to 5 short titles that match each point as they make it (`"at": "their exact words"`), like "stop waiting / for *clarity*". Two short lines each, and exactly ONE word in `"italic"` (it turns into the thin italic in their color). Never invent points they didn't make.
- **Captions** are automatic: one bold white word at a time, a few inches under the chin (`caption_y`, default 1360; check a frame and move it if it covers the face). Put 4 to 8 `emphasis` words per 30 seconds (the words they lean on); those bounce with a pop.
- **Handwritten pop-ups** (`"notes"`), 1 or 2 per video: a short line that repeats or answers what they're saying, like "you don't have to have it all figured out", at the moment they say it.
- No other effects unless they ask. If the picks don't name a preset, use The Original Yap.

### Signature Talk (`signature.py`): clean one-word talking style
`python3 scripts/make_base.py <project>` then `python3 scripts/signature.py <project>`.
- **Hook** (`"hook": {"line1", "line2", "italic"}`): written from what they say, two short lines, exactly ONE word in `"italic"`. It types itself in at the top with a cursor for about 3 seconds: tight bold white sans, the italic word in Playfair Display Italic in their color.
- **Then one word at a time above the head**: small words bold white, meaningful words in the big italic in their color (force with `"emphasis"`, block with `"plain"`). Check a frame: `"word_y"` (default 430) must sit above the head, never on the face.
- Soft shadow only. No pop-ups, effects or sound effects unless they ask.

### Soft Glass and Bold Highlight: `cards`
3 to 6 pop-ups, each tied to a phrase (`at` = exact lowercase words from the transcript; optional `after`, `offset`, `dur`). Types:
- Both: `search` (`queries`: [{`text`, `at`}]), `progress` (`label`), `notification` (`title`, `body`), `bubble` (`text`, `mine`, `right`, `tilt`), `pill` (`text`, `tilt`, `y`).
- Bold Highlight adds: `dark_pill` (`text`), `dark_note` (`title`, `body`), `icon_pop` (`kind`: cross or sparkle), `calendar` (`chips`: [{`text`, `at`}]).
Keep pop-ups out of the hook's first seconds. Never stack two at once. Don't use `sticky`.

### Studio effects (`fx`, any preset): all 35 are automatic
When the picks name effects from the Studio library, add an `fx` list to edit.json and burn them into the base **before** the preset:
```
python3 scripts/make_base.py "<project>"
python3 scripts/fx_live.py "<project>"     # keeps base_clean.mp4, writes base.mp4 with the effects
python3 scripts/<preset>.py "<project>"
```
Each entry has `type` and `at` (exact lowercase words from the transcript; optional `after`, `offset`, `dur`). All text comes from what they say; all colors come from their palette accent. Studio names work as types too (e.g. "Push-back reveal").

Also add to edit.json when used:
- `brand`: {`name`, `first_name`, `handle`, `bio`}, taken from their HQ or picks. Used by Phone mock-up, Frame break and Name intro.
- `photos`: paths to any pictures or screenshots they attached. A `photos/` folder in the project works too.
- `broll`: a few of their B-roll videos from the library. Sharp stills are pulled from them when there aren't enough photos, and from their own video as a last resort.

**Cards and text**
- `timer` (Timer card): `line`, `accent`, `done`, `from_secs`, `to_secs`
- `chart` (Chart grow): `title`, `labels`, `values` (0 to 1)
- `graph` (Glass graph): `label`, `value`
- `sales` (Sale notifications): `app`, `title`, `body`, `count`
- `notify` (iPhone notification): `app`, `title`, `body`
- `comment` (Pinned comment): `handle`, `text`
- `prompt` (Prompt box): `text`, optional `header`
- `terminal` (Terminal): `title`, `command`, `items`, `tag`
- `article` (Highlighted article): `lines`, `highlight`
- `step` (Step header): `step`, `title`, `sub`
- `led` (LED word): `word`
- `checklist` (Checklist): `title`, `items` (up to 5, tick off one by one)
- `labels` (Labels): `items` (2 to 3 short qualities)
- `feature_tags` (Feature tags): `items` (strings or {`text`, `icon`})
- `keyword_cloud` (Keyword cloud): `words` (up to 8 things they list)
- `text_thread` (Text thread): `contact`, `messages` [{`text`, `mine`}]
- `style_cards` (Style cards): `names` (2 to 4 options), optional `tag`; pictures from photos
- `before_after` (Before / after): `before` and `after`, each {`big`, `sub`}
- `name_intro` (Name intro): `name`, optional `hi`; two of their photos beside it
- `phone` (Phone mock-up): `name`, `bio`, `button`; avatar and grid from photos
- `screenshot` (Screenshot drop): `image` (their screenshot; otherwise one of their photos)
- `white_page` (White Page): `title`, `lines` (typed on a plain page while they keep talking)

**Camera (they're cut out so graphics can sit behind them)**
- `orbit` (Orbit): `word`; 3 photos circle them
- `glass_type` (Glass type): `word` rises behind them
- `cover_story` (Cover story): `title` masthead behind their head, `sub`, `side`
- `photo_wall` (Photo wall): 6 photos pin up behind them
- `doodle` (Doodle): white outline plus hand-drawn doodles
- `green_screen` (Green screen): `image` becomes the background, or a title card from `title`
- `frame_break` (Frame break): a frame drops and they stay in front of it; `handle`
- `paper_cut` (Paper cut): they become a cut-out on a notebook page; `tag`
- `vertigo` (Vertigo): the room pushes away behind them
- `push_back` (Push-back reveal): the video shrinks to a card with photos around it
- `zoom_through` (Zoom-through cut): zoom-blur into a flash, for a topic change
- `digital_zoom` (Digital zoom): black-and-white punch-in; `word`
- `shutter` (Shutter strike): flash, and the moment drops in as a print

Rules:
- One effect at a time (fx_live trims overlaps).
- None in the hook's first 3 seconds.
- **Every effect must make sense on its own line.** Add one only where the words literally call for it: a list → checklist, a number or growth → chart, a text or message they mention → text thread or notification, a before/after → before/after, a name or intro → name intro. If nothing on a line calls for an effect, use none there.
- **Never invent.** Text inside an effect uses their exact words (or a short, plain version of them). No made-up headlines, app names, senders, news framing ("Local family reports"), brands or numbers they didn't say.
- **Match their tone.** Playful effects only on playful lines; calm, faith or heartfelt lines get calm effects or none.
- **In the storyboard you send with the finished video, list each effect with the words it sits on,** so they can ask to swap or remove any.
- **Photo-print (Polaroid) effects** (`orbit`, `photo_wall`, `shutter`, `name_intro`, `push_back`) only when the line is about a memory, a moment, a photo, their family or life, or introducing themselves, AND they have real photos for it (attached, or in their B-roll library). Never fill them with stills from the talking video or the Studio's example photos. At most one per video; if nothing fits, use a non-photo effect instead.
- 2 to 5 effects for videos under 45 seconds, up to 8 for long ones, each on the line it fits (the Studio's "best for" note).
- Captions hide automatically under full-screen and big-card effects.
- Camera effects need `onnxruntime` (the script installs it if missing). Without it they still render, just without the cutout.
- Text thread, Checklist and Labels can also be the preset's own `cards` (`bubble`, `pill`) if they asked for that look.

### Pink Pop: floating photo cards (`photos`)
Cards float in **right when the creator talks about that moment**, so they mean something. Never use stills of the creator's own talking video.
```json
"photos": [
 {"src": "<B-roll clip or photo>", "at": "living their life", "ss": 0.8},
 {"src": "<B-roll clip or photo>", "at": "move your feet", "ss": 1.0}
]
```
- `Floating cards: ... from my B-roll` → look at frames of their B-roll (`ffmpeg -ss 1 -i clip -frames:v 1 f.jpg`) and match 2 to 5 clips to things they actually say (family → family clip, "moving forward" → driving or walking clip). `ss` = the best moment in the clip.
- `... photos or clips I'm attaching` → use those, each at the line it fits.
- `none`, or no B-roll available → leave `photos` out. If B-roll is missing but they wanted cards, say so and offer to add them once they attach some.
- At most 2 cards on screen at once; each stays about 2.6 s.
- With photos, the hook moment also gets an Orbit: the cards circle the head, passing above the forehead and below the chin.

### Typewriter: `plan.json`
```json
{"face_y": 330,
 "pages": [{"a": 0.0, "b": 2.3, "big": "CLARITY?", "small": "STOP WAITING FOR A SIGN"}],
 "splits": [{"a": 16.3, "b": 18.2, "broll": "<B-roll clip>", "crop_y": 360, "ss": 0}]}
```
Times are in the **cut** timeline (`timeline_words.json` `t` values). Pages: 1 to 3 white title pages (big word + small line) on key moments, the first one as the hook. Splits: 1 to 3 B-roll-on-top moments that match what they say. `broll` can be a clip or a photo (photos get a slow push-in); always use their B-roll here, never a words card. Optional `"accent"` sets the page eyebrow color. Captions are typed on automatically and never run over a split.

### Pink Label
Caps captions 2 to 3 words at a time, pink text on solid black label boxes, centered just under the face; the hook shows in the same style, bigger, near the top for the first seconds. Text color = the palette `accent` (falls back to pink #F79EBB if the accent is too dark to read on black). Optional in `edit.json`: `label_text`, `label_box` (HEX), `caption_size` (small, medium, large), `caption_y` (default 1250), `hook_y` (default 360). Move `caption_y` up or down if a frame check shows the label covering the mouth or chin. No pop-up cards in this preset; zoom punches still apply.

### Chunky Word
One huge word at a time, tightly spaced, centered above the head (`word_y`, default 440; move it if a frame check shows it on the face). Words in `emphasis` switch to the creator's chosen color (the palette `accent`, or `word_accent` to override) and get a period when a pause follows: pick 4 to 8 punchline words. Hook: `line1` white, `line2` in their color, `dur` about 1.8.
Optional: `"name_intro": {"at": "hi I'm", "line": "i'm Destiny", "script": "Alexis", "dur": 2.2}` when they introduce themselves (big white line bottom right, script name in their color).

## 5b. Sound effects (on unless the picks say `Sound effects: off`)

After the video renders, add sounds with `python3 scripts/sfx.py <project> <out.mp4> <out.mp4>`, using a `"sounds"` list in edit.json:
`"sounds": [{"id": "whoosh", "t": 0.0}, {"id": "pop", "at": "exact words"}, {"id": "zoomin", "at": "this changed everything"}]`
(`at` = their words, found in the finished video, so cuts don't matter; `t` = an exact second.) The 30 sounds are in `sounds/sounds.json`. Their own sounds: if they have a `Sounds` folder (`Desktop/Brand Dream Team/Sounds/`), set `"sounds_dir"` to it and use a file's name as its id.

**Every sound must land on something the viewer sees happen at that exact moment**: an effect or card appearing, a zoom, a cut to a new section, the hook or ending line. Use `t` = that event's start time in the finished video (from the render plan), not a guess from the words. No sound on plain talking, no "filler" sounds to keep it lively, and if you're not sure a moment deserves one, leave it silent. Fewer is always better than random.

If the picks say `Sound effects: only use these`, use only those sounds (on the moments they fit, and none where none fits). If they list favorites, use those first. Sounds follow what happens on screen, never random:
- Hook appears at 0s: `whoosh` (or `glitch` for tech/AI topics). Ending line: `whoosh_out`.
- A zoom punch: `zoomin` (and `zoomout` when it pulls back). A key word pops in the captions: `pop` or `pop_soft`. A pop-up image or card: `pop_soft` or `drip`.
- A list or steps: `tick` per item (or `marker` when they're writing or planning). A question to the viewer: `question`.
- Money, sales, launches: `chaching` (big) or `coin` (small). Wins and results: `sparkle`, `success` or `levelup`.
- A text, DM or message: `notify`. "Wait..." or a twist: `tapestop`; "let's go back": `rewind`. Mistakes, "don't do this": `buzzer`; a funny fail: `slide`; playful: `boing`, `pluck`.
- Sweet, family, kids: `aww`; a surprising fact: `crowd`; a word they "can't say": `bleep`; throwing out an old idea: `crumple`.
- Building to a reveal: `riser` (ends right on the reveal line). Faith or heartfelt moments: `glass` or `swell`, quietly, or nothing.

Keep it light: about 1 sound every 3 to 5 seconds at most (4 to 8 in a 30-second reel), never two within a second, and none under a sentence that needs to be heard clearly. Calm or faith videos get fewer and softer sounds (`gain` 0.2). Show the sounds in the storyboard with the effects.

## 6. Check, then deliver

Grab 6 to 8 frames (`ffmpeg -ss <t> -i out.mp4 -frames:v 1 f.png`) and look at them: captions readable and off the face, nothing overlapping, hook not cut off, cards on the right moments. Fix and re-render if needed.

Deliver each video with a short note: preset, colors, hook, effects and where they land, any transcript guesses. Offer one tweak. If the picks include `Post caption`, write it from **their transcript** (what they actually said in this video, in their Brand DNA voice; never reuse the Studio's example caption) after they approve the edit, show it ready to copy, and save it to their HQ's `library` collection (Title, Type "Reel", Preset, Hook, Caption, Status "Ready to post", Created) if you have their **Dream Team HQ**.

**Close it out on their HQ board.** When the edits are delivered, find the matching Video Editor task in their HQ's `tasks` (Status "In progress", e.g. "Batch edit 5 videos") and set Status "Done" and DoneAt (now), plus an `activity` line "Finished: <task>". If you can't reach their HQ from this chat, end with: "All done! Tap Done on '<task>' in your HQ, and your Content Strategist will offer captions."

## 7. Batch and versions

- **Several videos at once:** prepare all, then render one at a time without stopping for approval, and deliver each as it finishes with its own short storyboard. Suggest 3 to 5 videos per sitting; more uses a lot of the creator's Claude usage.
- **"Give me 3 versions"** (or 2 to 5): same video, different hooks and opening, a different pick of effects, and (if asked) a different order of their own sentences. Name them `-v1`, `-v2`, `-v3`. List each version's hook in its storyboard.
- Default is 1 version per video.

## YouTube videos ("Brand Dream Team: edit my YouTube video")
**Long videos never go through the chat.** Claude chats can't take files over about 500 MB, and an 8-minute phone video is usually 1–3 GB. YouTube edits run on their computer, in the Claude desktop app, from `Desktop/Brand Dream Team/Raw footage/` (the file they name in the picks, or the newest video there). If they're on their phone, try to attach a long video, mention a size limit or an upload that failed, or the folder has no video, reply right away with these steps and nothing else:
1. On your computer, put the video in **Desktop → Brand Dream Team → Raw footage** (AirDrop or iCloud/Google Photos to the computer first if it's on your phone).
2. Open the **Claude desktop app** on that computer and paste your picks in a new chat. Don't attach the video.
3. Claude finds it in the folder and edits it.
YouTube editing needs a computer. If they don't have one, say so kindly and offer what works from the phone (Reels and Vlogs). Never suggest exporting, compressing or splitting the video.

Wide (16:9, 1920×1080) talking videos: frosted cards, a split panel the speaker slides away from, bold white type with accent words in their accent font, two-line subtitles at the bottom left.
```
python3 scripts/prepare.py "<video>" "<project>"
# edit.json: "size": [1920, 1080], "punch": 1.06, plus a "yt" block (see the top of scripts/yt_look.py)
python3 scripts/make_base.py "<project>"
python3 scripts/yt_look.py "<project>"
```
**No sound effects in YouTube videos.** The YouTube picks have no sound option, so don't run `sfx.py` on the long video. (The 3 Shorts follow the Reels rules in 5b.)

**Studio options → edit.json**
- "Open with my strongest moment": read the transcript, pick the most powerful 5–10 seconds (a full thought, not cut mid-sentence) and set `"cold_open": [start, end]` (source seconds). It plays first, then the video from the top.
- "Cut pauses and bad takes" off → `"cut_pauses": false`. On (default): pauses are cut; also leave out obvious retakes by trimming `start`/`end` or splitting into two projects.
- "Subtitles" off → leave the subtitle step out (`"yt": {"subs": false}`); on → two-line subtitles.
- "Also make 3 Shorts": after the long video, cut 3 of the strongest 20–45 s moments and edit each as a 9:16 reel with their Reels preset (section 1 onward). Deliver them with the long video.

**All 33 Studio YouTube edits are already built in 16:9** (yt_look.py + yt_fx.py). Never write new effect code or "16:9 versions" of Reels effects; if a picked edit seems missing, the plugin is out of date: tell them to update (Customize → Plugins → Brand Dream Team → Update) and start a new chat.
**Studio edit names → `yt` keys** (only use the ones they picked; place each on the line it fits, one at a time, words from their own transcript):
Big title → `titles` · Checklist → `checklist` · Slide-over list → `list` · Slide-over text → `compare` · Before / after → `compare` with `thumbs` · Slide-over screen → `fx` `panel_app` (their screen recording or screenshot) · Showcase grid → `presets` · and in `fx`: Name card `name`, Corner words `corner`, Corner note `note`, Call to action `cta`, Clock card `clock`, Day counter `days`, #1 meter `meter`, Message pop-up `message`, Calculator `calc`, Pop-up plan `plan`, Phone + folder `phone`/`folder`, Glass type `glass_type`, Cover story `cover_story`, Labels `labels`, Keyword cloud `keyword_cloud`, Terminal `terminal`, Style cards `style_cards`, Feature tags `feature_tags`, Prompt box `prompt_box`, Screenshot drop `screenshot_drop`, Sale notifications `sale_notifications`, iPhone notification `iphone_notification`, Digital zoom `digital_zoom`, Green screen `green_screen`, Push-back reveal `push_back`, Photo wall `photo_wall`.
Effects that need pictures (style cards, photo wall, push-back, screenshot drop, green screen picture) use the creator's own photos or screenshots, never stock or someone else's. If they didn't attach any, ask, or skip that effect and say so.
`yt` also holds `accent` (subtitle words drawn in the accent font). Render straight away, then send the video with its storyboard (timestamps · edit · words) so they can ask for changes.
Brand: colors come from their `palette` (accent → the light accent on dark glass and a deeper shade on white cards; `on_accent` → text on accent pills), and fonts follow their reel preset (`"look"`). Their `brand_fonts` apply here too (or `yt.fonts` to override just the YouTube look). Never use Destiny's pinks for someone else's video unless their palette is pink. Never color-grade the footage; HDR is converted to SDR only.

## 9. Vlogs ("Brand Dream Team: edit my vlog")
The picks name one of 11 looks plus its text, a title color and optional extras. Use `scripts/vlog_styles.py`:
1. Look at every clip (frames + any speech) and pick the best moments, in the order they were filmed: about 1–1.3 s each (mini vlog about 0.85 s). The length follows their clips; don't pad or force 30/60/90 s.
2. Write `<project>/vlog.json` (format at the top of the script): `style` (glimpse, dayinmylife, adayin, weekenddiaries, dailyvlog, minivlog, weekendglow, travel, scriptdiaries, recap, morning), `text` (their fields, in order), `color` (title color hex), `extras`, `clips` [{file, start, dur, label}] (labels only matter for Time stamps), `name`.
3. `python3 scripts/vlog_styles.py "<project>"` → `<project>/out/<name>.mp4`.
4. Deliver it with the storyboard (clip · moment) so they can ask to swap or drop any.
Rules: no music (they add a sound in the app), no color grade (HDR → SDR only), the clips keep their own look. Their own saved vlog presets (My Presets) come before these looks when picked. Offer to make it a carousel when done.

## Carousels ("make it a carousel")

1080×1350 slides in the creator's look: cover, one slide per point, closer with a save/comment line, their handle and a 1/N → counter. Never grab stills at a fixed time: use `best_still(src, out)` from `scripts/best_still.py`, which samples the clip and picks the sharpest frame with a clear front-facing face (`need_face=True` when the slide is about them). Crop so the face sits in the top third and never cut off the eyes. Check every slide before sending; replace any that is blurry or has a half-turned face.

## Rules

- iPhone clips are often HDR. Every script converts them to normal (SDR) video with one neutral setting (scripts/sdr.py), so brand colors and white text look right on phones. In B-roll reels every clip is also matched to the same brightness and color, so the whole reel looks like one shoot. Never skip or tweak this per video.

- Never post, upload or send anything for them.
- Never delete or change their originals.
- If something fails, say what happened in one line and what you'll try next.
