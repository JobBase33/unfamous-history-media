# Channel Rules & House Style (use for ALL videos)

Rules are in priority order. If two conflict, the higher one wins.

---

## RULE 1: Historical accuracy comes before everything else
Accuracy beats jokes, pacing, cost and convenience.

**Script**
- Every factual claim needs a named source: an ancient author with a work and passage, or archaeology from a named site.
- List every claim in a "History check" table at the end of the script, before any audio is recorded.
- No popular myths. If a myth is famous (the "vomitorium", the "bread dole" in 100 AD), the video either corrects it or leaves it out.
- Be exact about dates. Say "c. 100 AD" and keep every detail to that period. Example: grain, not bread, was handed out until about 270 AD.
- When sources disagree or evidence is thin, the narration says so ("probably", "we think", "one poet claims").
- Quotes and paraphrases must match the source. Don't stretch what a writer said.

**Images:** every prompt must spell out the period-correct details, because AI image models default to Hollywood or Greek clichés. Video 1 hit all of these mistakes:

| Topic | Correct | Wrong (what AI draws) |
|---|---|---|
| Gladiators | Type-specific gear, e.g. *murmillo*: brimmed helmet with a face grille, tall curved shield | Greek or Spartan Corinthian helmets |
| Dining | Recline on the left elbow, wearing a tunic or *synthesis* | Wearing a toga at dinner, or sitting on chairs |
| Morning greeting (*salutatio*) | Clients must wear the toga | Tunic |
| Baths | Hypocaust: hot air under a floor raised on brick stacks, from a separate furnace | Open flames under the floor |
| Homes of the poor | Stools and benches, shutters (no glass), iron ring or latch handles | Modern chairs and tables, round doorknobs |

**Checks before rendering**
- Look at every generated image and list any wrong details: clothes, objects, architecture, technology, people.
- Regenerate anything wrong before rendering. No "close enough".
- Keep a short check-list file for each video (`videoN_history_check.md`).

## RULE 2: Content focus is facts, not Marcus's personal story
*(This applies from Video 2. Video 1 is kept as it is.)*
- The narrator explains **what people did, how things worked, and what you would see**. The everyman character is a **guide or viewpoint** walking through the world, not the plot.
- Spend screen time on **what he's seeing around town**: streets, shops, trades, food, buildings, crowds, tools, prices, laws and customs. Each shot should teach something.
- Keep his personal errands short (saying hello, his own feelings, going back and forth). One or two lines at most, only to link scenes or land a joke.
- Aim for at least one concrete, checkable fact every 10–15 seconds of narration.
- Humour stays dry and quick, and comes from the facts themselves, not from invented drama.
- Keep the "day in the life" structure: dawn to night, about 8–9 minutes.

---

## Visual style
Approved 13 Dec 2026, version B of the Video 1 style test.
- Master image: `video1/v2/test_b.png`
- ElevenLabs flow `dkMed2MgsKLYLnpK1ZMs`, node `Aa8qjmriuFlUg3I2tuOE`, generation `h6uYVFr23k3QWlP64mrw`

Every shot is ONE complete AI image, with the character and the background drawn together. Never paste a separate character onto a separate background. Always wire the master image in as the reference image.

### Style prompt (prefix every image prompt with this)
> Wide 16:9 cartoon illustration in EXACTLY the same art style as the reference image: flat hand-drawn comic style, thick dark-brown ink outlines on everything, flat muted colors with very light shading, warm earthy palette (cream, terracotta, olive green, wood brown, beige plaster), clean and uncluttered. Other people are simple cartoon humans with small friendly faces. [ERA/PLACE], historically accurate details. No text, no letters, no writing, no watermark.

### Main character (the everyman guide)
Stick-figure man:
- very large, perfectly round, off-white head
- short, black, curly, puffy hair
- two small black dot eyes, small thin eyebrows, tiny line mouth, no nose
- thin black stick arms and legs
- outfit per era and situation (Rome: a cream knee-length sleeveless tunic with a rope belt and brown leather sandals; a white toga only where custom required it)

Other people are simple cartoon humans with small normal faces.

### Motion
- **Stills only, always.** Every shot shows the whole picture, held still. No zoom-ins, no crops or close-ups, no camera pans (user's rule, Dec 2026). To change what's on screen, cut to a different picture.
- Soft cross-fades between shots, and calm pacing.
- Hand-drawn captions use the Patrick Hand font. Use them for Latin terms, dates, numbers and sources.
- No puppet-style limb animation.

### Audio
- Voice: Christian – Warm Documentary Narrator, ElevenLabs `eleven_v4`, voice_id `KMLpM4tgKxYUlv81Ue0p`.
- `[pause]` and `[dryly]` tags are allowed.

### Image model and cost
- Model: `gpt-image-2.5-sunburst`, with the master image as the reference
- Output: 1280x720, upscaled to 1080p
- Cost: 216–433 credits per image with the reference wired in (the price doubled partway through Video 1)
- Video 1 used 70 images, about 24,000 credits

### Tools
- `video1/shots_v2.py`: the shot list format (times, prompts, captions, camera)
- `video1/render_v2.py`: the renderer

---

## Titles and thumbnails (every video, based on Income School's "How to Get People to Click on Your Videos")
- **Order:** idea → title → thumbnail. The thumbnail is made after the title, and the two work as a pair.
- **Accuracy rule applies here too:** no clickbait. The title and thumbnail must promise only what the video delivers, and every fact in them needs a source.
- **Title:** under 70 characters; clear on the first read; at least one interest word (gross, really, secret, truth, weird...); includes the search keywords ("ancient Rome", "day in the life", the era); title case; tells the viewer why they'd care.
- **Thumbnail:** generated in the house style with the reference image wired in. Marcus (or the episode's guide) is big and on the left, showing one clear emotion; the right side is simple background with room for text. One standout element, and you should be able to explain it in one sentence.
- **Thumbnail text:** 0–3 words in Patrick Hand, yellow `#FFD640` with a thick dark-brown outline, upper right. It must add to the title, never repeat it.
- **Make 2–3 versions** (e.g. a gross-fact word, the year, no text) and run YouTube's Test & compare. Check CTR at 48 hours and 7 days, and average percentage viewed (low means the video didn't deliver on the promise).
- **Shorts:** 8 or so clips of 15–60 seconds, cut at sentence ends, 1080×1920 with a blurred background, a hook line at the top (a sourced fact, never an exaggeration) and word-by-word captions. Tool: `make_shorts.py`.

---

## Series lineup (set by the owner)
1. A Day in the Life of an Ordinary Roman (c. 100 AD) ✅ published
2. A Day in the Life of a Roman Gladiator (c. 100 AD) ← in production
3. A Day in the Life of a Caveman. *Accuracy note for later:* most Stone Age people didn't live in caves full-time. Pick a specific time and place (e.g. Ice Age Europe, about 20,000 years ago) and bust the "caveman" myths.
4. A Day in the Life of a Knight (1400s). Pick a specific country and decade.
5. A Day in the Life of an Egyptian Pyramid Builder (Giza, c. 2560 BC). Paid workers, not slaves (workers' village at Giza, Merer's diary).
Each episode's outro teases the next one.
