# Text style and text animation (React website)

One set of rules for every word on the MindPROS website: size, font, colour, movement, phone layout and readability. Read it before changing any text in `app/src`. Written 2026-12-26 from the code as it was that day.

**Status:** applied to every LCG on 2026-12-26 at the owner's request, and checked in a browser (see the log). The owner has not yet looked at the result and approved it. A scene's own brief (`LCG0102.md`, `LCG05.md` and so on) decides the wording and the moment a text appears. This file decides how it looks and moves.

**Never change the wording** while fixing style.

## 1. Skills

| Skill named in the owner's list | Installed | What to use |
|---|---|---|
| `pros-kinetic-typography` | Yes | Its rules are built into sections 5 to 7. It is a manual command: the owner types `/pros-kinetic-typography <text to animate>` |
| `pros-typography` | No | Sections 3 and 4 |
| `pros-text-effects` | No | Sections 5 and 6 |
| `pros-editorial-design` | No | Section 4, body text and line length |
| `pros-accessible-typography` | No | Section 7 |
| `pros-responsive-typography` | No | Section 8 |
| `pros-3d-typography` | No | Section 6, 3D text |

The missing skills are not needed to do this work. Installed skills that also help, typed by the owner: `/pros-scrollytelling` (scroll timing) and `/pros-motion-design` (buttons and small movements).

## 2. What was wrong

All 11 points were worked on 2026-12-26. Kept here so the same mistakes do not come back.

| # | Problem | Where | Fix |
|---|---|---|---|
| 1 | Section titles have many different sizes. On a 1440 × 900 screen they run from 36 to 53 px, and LCG05 uses 66 and 104 px | All LCGs | Shared sizes, section 3 |
| 2 | The LCG05 opening title (up to 116 px) is bigger than the main Hero title (up to 88 px) | `LCG05-Products/editorial.module.css` | Limit it to the Hero size |
| 3 | LCG05 titles ask for Inter Tight weight 500, but the page loads only 600, 700 and 800, so the browser uses 600 | `app/index.html`, LCG05 styles | Ask for 600 |
| 4 | Small labels differ: 11 to 16 px, letter spacing from none to 0.16em, capitals set by style only in some places | All LCGs | One label style |
| 5 | Several light blues do the same job: `#7dd3fc`, `#9ccbff`, `#7fc1ff` and others | All LCGs | One accent |
| 6 | Phone body text is below the 16 px minimum in the LCG01/02 brief: 14 px, with list points at 13 px | `LCG03-Capabilities/ui/text.module.css`; LCG01 philosophy and the LCG02 scenes that share its styles | 16 px |
| 7 | Some labels can shrink to 11 px | LCG01 philosophy (phone), LCG05 showcase and details, LCG06 signs and captions | 12 px minimum |
| 8 | Headline lines keep drifting sideways while people read. The LCG01/02 brief says "Keep words still during reading" | `core/animation/TextMotion.js`, `DRIFT` | Set the drift to 0 |
| 9 | Headlines arrive in two ways: LCG03 to LCG09 films tilt 2° as they rise, LCG01/02 do not | `TextMotion.js` and each `animation.gsap.js` | One arrival, section 5 |
| 10 | **Screen readers lose the contact links.** `SplitText` hides the inside of a split heading from screen readers, and these headings contain a link. The later list of all four links is not affected | `LCG09-Connectivity/components/P09-C02-ContactChannels/index.jsx`, through `TextMotion.js` | Do not split a heading that contains a link or button |
| 11 | Dim grey text `#6f7f9c` has 4.8:1 contrast on the LCG05 background, but only 3.6:1 on a lighter navy such as `#1b2a44` | `LCG05-Products/editorial.module.css` | Use `#8d9bb6` |

## 3. Shared sizes

These are in `app/src/index.css`. Each style file uses the variable, never its own number. If this copy and `index.css` differ, `index.css` is right.

```css
/* One set of text sizes, colours and shades for the whole site (text_style.md).
   Style files use these and never a size of their own. */
:root {
  --type-hero: clamp(2.5rem, min(4.8vw, 10.5vh), 5.5rem);
  --type-section: clamp(2.125rem, min(3.6vw, 7.2vh), 4rem);
  --type-section-narrow: clamp(1.875rem, min(2.8vw, 5.8vh), 3.25rem);
  --type-block: clamp(1.1875rem, min(1.6vw, 3vh), 1.75rem);
  --type-lead: clamp(1.125rem, min(1.45vw, 2.7vh), 1.5rem);
  --type-body: clamp(1.0625rem, min(1.3vw, 2.4vh), 1.375rem);
  --type-ui: clamp(1rem, 1.15vw, 1.125rem);
  --type-small: clamp(0.9375rem, 1vw, 1rem);
  --type-label: clamp(0.875rem, 1vw, 1rem);

  --text-strong: #f4f7fb;
  --text-body: #d3dcea;
  --text-quiet: #9fb0c8;
  --text-accent: #7dd3fc;
  --page-dark: #071329;

  /* Where the text starts, and the dark side behind it. */
  --text-left: 6%;
  --shade-text: rgb(3 7 16 / 0.94) 0%, rgb(3 7 16 / 0.88) 28%, rgb(3 7 16 / 0.6) 41%, transparent 58%;
  --shade-text-narrow: rgb(3 7 16 / 0.94) 0%, rgb(3 7 16 / 0.86) 23%, rgb(3 7 16 / 0.42) 33%, transparent 42%;
  --shade-text-phone: rgb(3 7 16 / 0.97) 0%, rgb(3 7 16 / 0.94) 44%, rgb(3 7 16 / 0.6) 55%, transparent 68%;
}

/* Phones and upright tablets: same rule as DeviceProfile.js. */
@media (max-width: 767px), (orientation: portrait) and (max-width: 1024px) {
  :root {
    --type-hero: clamp(2.125rem, 10vw, 3.5rem);
    --type-section: clamp(1.75rem, 7.8vw, 3rem);
    --type-section-narrow: clamp(1.625rem, 7.2vw, 2.75rem);
    --type-block: 1.125rem;
    --type-lead: 1.0625rem;
    --type-body: 1rem;
    --type-ui: 1rem;
    --type-small: 0.875rem;
    --type-label: 0.8125rem;
  }
}

@layer base {
  html {
    font-family: var(--font-sans);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }
}

/* Short phones (iPhone SE size): less room under the picture. */
@media (max-width: 767px) and (max-height: 740px) {
  :root {
    --type-hero: 1.875rem;
    --type-section: 1.5rem;
    --type-section-narrow: 1.4375rem;
    --type-block: 1.0625rem;
    --type-lead: 1rem;
    --type-body: 0.9375rem;
    --shade-text-phone: rgb(3 7 16 / 0.97) 0%, rgb(3 7 16 / 0.94) 54%, rgb(3 7 16 / 0.6) 66%, transparent 80%;
  }
}
```

| Role | Font | Weight | Line height | Letter spacing |
|---|---|---|---|---|
| Hero | Inter Tight | 600 | 1.04 | -0.03em |
| Section title | Inter Tight | 600 | 1.08 | -0.025em |
| Block title, card title, product name in a list | Inter Tight | 600 | 1.2 | -0.015em |
| Figure (statistics) | Inter Tight | 600 | 1 | -0.03em, `tabular-nums` |
| Lead and body | Inter | 400 | 1.5 | 0 |
| Button, link, navigation | Inter | 500 | 1.2 | 0 |
| Label above a title | Inter | 500 | 1.5 | 0.1em, capitals by CSS |
| Caption, note | Inter | 400 | 1.4 | 0 |

- **Two fonts only:** Inter Tight for titles, Inter for everything else. Chakra Petch (`--font-nav`) is only for "Back" and the buttons to the sections before and after (owner's request). JetBrains Mono is only for the developer tools.
- **LCG02 uses the narrow title size** because its text column is only 28 % wide and its lines cannot wrap. A bigger size would cut words off.
- **Short phones** (740 px high or less) use slightly smaller text, 15 px for body, and the text starts higher, so nothing runs off the screen.
- **The LCG09 opening** is ordinary text, centered above the keyboard (owner, 2026-12-26). It no longer places single letters.
- **One accent colour.** LCG06 sector colours, LCG05 product colours and LCG07 gold step numbers stay, because they carry meaning.

## 4. The 20 kinds of text

"Rise", "Fade" and "Swap" are defined in section 5.

| # | Text | Style | Movement |
|---|---|---|---|
| 1 | Hero heading | Hero. Two or three lines, one part in the accent colour | Rise |
| 2 | Section heading | Section title. `text-wrap: balance` | Rise |
| 3 | Subheading | Block title | Fade |
| 4 | Paragraph | Body, 45 to 65 letters a line (`max-width: 34rem`), three or four lines over a picture | Fade as one block |
| 5 | Animated headline | Same style as 1 or 2. Movement never changes the size or weight | Rise |
| 6 | 3D text | Section 6 | In the Blender film |
| 7 | Particle text | Section 6 | Not used (removed from the LCG09 opening at the owner's request) |
| 8 | Typing and decoding | Section 6 | Not used (typing removed from the LCG09 opening at the owner's request) |
| 9 | Product name | Section title when it is the subject, block title in a list. Written exactly as the product is named | Swap |
| 10 | Product description | Body, tagline in Lead | Swap, after the name |
| 11 | Card title | Block title, two lines at most | Fade |
| 12 | Card description | Body, never below 16 px on phones | Fade with its card |
| 13 | Navigation | 16 px, 500. Current page shown by colour and `aria-current` | None on load, colour on hover |
| 14 | Button | 16 px, 500, at least 44 px high, says what happens ("View all clients"). One look for the whole site: the classes `mp-btn mp-btn-primary` (the one main action) and `mp-btn mp-btn-secondary` (every other button) in `index.css`, 10 px corners. "Back" has no box, Chakra Petch and a blue arrow, so it stands apart from the content (`mp-btn mp-btn-plain`, owner's request). The buttons to the sections before and after, at the bottom, are fully see-through with a thin light blue border (`mp-btn-nav`), with blue text in Chakra Petch (owner's request). Style files take them with `composes` and add only the place on the page. Arrows are the line icon `components/Arrow.jsx`, never typed characters. Labels on pictures have 8 px corners and the same dark ground | Fade in last. Hover changes colour only |
| 15 | Statistics | Figure, with its caption in Body beside or below | Count, section 6 |
| 16 | Quote, tagline | Lead or block title. No fake quotes, and a named source | Fade by line |
| 17 | Caption, label | Label or small. 12 px minimum | Fade first, before the title |
| 18 | Scene transition text | One short line, section title | Rise, then fades before the next title |
| 19 | Text on a 3D object | Section 6 | Moves with the object |
| 20 | Phone and tablet | Section 8 | Same moves, shorter |

## 5. Movement

**The scroll decides when a text comes. The reveal then plays in real time.** A reveal tied to the scroll distance is over after two turns of the mouse wheel, and the text seems to just appear.

| Move | What happens | Time | Ease |
|---|---|---|---|
| **Wipe** | The label above the title is uncovered from left to right | 0.8 s | `power3.inOut` |
| **Rise** | The title comes up word by word from behind a hidden edge. No tilt, no sideways drift | 0.9 s a word, 0.06 s apart | `power4.out` |
| **Follow** | Paragraphs fade and rise 22 px line by line, then list points, links and buttons one by one. In the scenes inside the PC a paragraph comes as one block | 0.8 s, 0.09 s apart | `power3.out` |
| **Swap** | In a list that opens, the old text fades out, then the new text fades and rises | 0.12 s out, 0.6 to 0.7 s in | `power2.out` |

**Order:** label, title, lead, paragraph, list, button. The last part starts within 0.8 seconds, so all of it is in place after about 1.7 seconds. Leaving follows the scroll. LCG05 keeps its own reveal, which already plays in real time.

**Place on a computer:** left, in the middle of the height (`top: 48%`), not at the bottom. The scenes inside the PC with an opening list start higher, so their title never jumps. The LCG03 and LCG04 text column is 33 % wide, to stay clear of the object.

**Rules**
1. Text stands completely still once it has arrived. The picture behind may move.
2. Text stays readable for at least 60 % of its part of the scroll.
3. Old text is gone before new text starts. Two titles are never on screen together.
4. Every time a text comes back on screen it is revealed again. A text that is scrolled past quickly is hidden at once.
5. Move only `transform` and `opacity`. No animated size, letter spacing or blur.
6. Split titles into words, not letters.
7. No endless movement, flashing, glow or gradient text.
8. Every text must finish and still be readable for at least half a second at a normal scroll (one screen height per second). A paragraph needs about two screen heights of scroll. If the film moves on sooner, add a pause: `holds` in `story/story.json` (LCG06, 08, 09) or `HOLDS` in `story/clock.js` (LCG03/04, 07). LCG06 pauses are also set in `pack08.py`, or the next film update removes them.
9. A pause must start before the text begins to leave (0.45 story seconds before its `to`). Otherwise the text rests half faded.

**Use the existing code**

| Where | Tool |
|---|---|
| LCG03, 04, 06, 07, 08, 09 films | `core/animation/TextMotion.js`, through each section's `Cue.jsx` |
| LCG01, LCG02, phase00 | `hooks/cinematic/useSceneText.js` with the scene's `animation.gsap.js`. The reveal is `sceneReveal` in `TextMotion.js`; the rest of the timeline is still in parts of the scroll (0 to 1) |
| LCG05 | `useSectionMotion.js`, `parallax.js` and the showcase `animation.gsap.js` |

Do not add another text animation library. GSAP and `SplitText` are already installed.

## 6. Special effects

| Effect | Rule |
|---|---|
| **Typing and particles** | Not used. The LCG09 opening had them until 2026-12-26 |
| **Decoding (scrambled letters)** | Not used. If the owner wants it, one short label in LCG04, 0.6 s at most, never a title, name, number or contact detail |
| **Counting numbers** | Only real amounts, such as LCG06 statistics. The count follows the scroll, reaches the exact figure early and stays there. Never count a year, phone number, contract number or code. Screen readers get only the final figure |
| **3D text** | Made in Blender as part of the film, not as live 3D in the browser. Six words at most. The same words also exist as HTML |
| **Text on a 3D object** | Product print is made in Blender. Text people must read or click is HTML placed over the object at a resting point, and hidden while the object moves fast |

## 7. Readable for everyone

- [ ] Contrast at least 4.5:1, or 3:1 for text of 24 px and more, measured on the **brightest** picture behind the text
- [ ] A dark gradient behind text, not a text shadow or a box
- [ ] One `h1` on the page, then `h2` and `h3` in order
- [ ] A split title still reads as one sentence to a screen reader
- [ ] A heading with a link or button inside is not split
- [ ] Decorative copies of text carry `aria-hidden="true"`
- [ ] Hidden text cannot be reached with the Tab key (`visibility: hidden`)
- [ ] With "reduce motion" on, all text shows at once and stays still
- [ ] At 200 % zoom nothing is cut off
- [ ] Meaning is never shown by colour alone

## 8. Phone and tablet

- [ ] Picture above, text below, 20 px side margins, room for the phone's bottom bar (`safe-area-inset-bottom`)
- [ ] Body and form fields 16 px or more (body 15 px on short phones), labels 13 px or more
- [ ] Title three lines at most, never cut off. Check the longest title at 360 px wide
- [ ] Buttons and links at least 44 px high
- [ ] Text that is too long scrolls or opens in steps. It is never made smaller to fit
- [ ] Same moves with fewer steps: a paragraph or list fades in as one block

## 9. Order of work

| Step | Work | Files |
|---|---|---|
| 1 | Add the shared sizes and colours | `app/src/index.css` |
| 2 | Fix the shared movement: no drift, no tilt, do not split headings with links | `core/animation/TextMotion.js` |
| 3 | LCG01, then LCG02 (LCG02 takes most styles from LCG01 philosophy) | Their `styles.module.css` |
| 4 | LCG03/04, 06, 07, 08, 09 | Each `ui/text.module.css`, or `clients.module.css` in LCG06 |
| 5 | LCG05 | `editorial.module.css` and its component styles |
| 6 | Desk pages, header and footer | `phase00/*.css`, `components/` |
| 7 | Counting numbers, only if the owner says yes | LCG06 statistics |

**Working with several chats:** one chat does steps 1 and 2 and tells the others, because those files affect every section. After that, each chat changes only its own LCG. Run `git status` first, and leave a file alone if another chat has unsaved changes in it.

**No new render is needed.** Text is HTML over the pictures, except 3D text and print on objects.

## 10. Check for each scene

Look only when the owner asks for a browser check. Use 1440 × 900, 1366 × 768, 390 × 844 and 375 × 667. Until then write "not checked in a browser".

- [ ] Every text uses a shared size and the correct role
- [ ] The wording is unchanged
- [ ] Nothing is cut off, and no title leaves one word alone on its last line
- [ ] Text does not cover the main object
- [ ] Order, times and stillness follow section 5
- [ ] Scrolling back and jumping both show the right text
- [ ] Sections 7 and 8 are ticked
- [ ] The owner has said yes

## 11. Owner decisions

| # | Question | Recommended |
|---|---|---|
| 1 | Use one title size across LCG03 to LCG09? | Done, on the owner's request |
| 2 | Bring the big LCG05 opening title down to the Hero size? | Done, on the owner's request |
| 3 | Stop the slow sideways drift of titles? | Done, on the owner's request |
| 4 | Make the LCG06 statistics count up? | Yes, following the scroll |
| 5 | Use the decoding effect anywhere? | No |

## Log

| Date | LCG | What changed | Checked in a browser |
|---|---|---|---|
| 2026-12-26 | None | File written, nothing applied | No |
| 2026-12-26 | LCG01 to LCG09, desk labels, footer | Shared sizes, colours, labels, dark areas behind text and button shapes. No drift or tilt. Headings with links are not split. Phone and short phone layout. LCG09 opening in the site fonts | Yes: 1440 × 900, 1366 × 768, 390 × 844, reduced motion. 375 × 667 for the 22 fullest scenes. Tablet and 200 % zoom not checked |
| 2026-12-26 | LCG01 to LCG04, LCG06 to LCG09, PC overview and exit | Reveal in real time instead of by scroll distance. Text moved from the bottom to the middle. LCG03 and LCG04 column narrower | Yes: filmed frame by frame in 13 scenes, 28 placements at 1440 × 900 and 12 at 390 × 844 |
| 2026-12-26 | Desk (phase00) | Pointing at an object shows only its section title (block title, Rise) in the accent colour, on a faint blue light instead of a dark fade (owner's request): no frame, no device name. The desk navigation uses the body size at the owner's request, not 16 px | No |
| 2026-12-26 | LCG01 to LCG04, LCG06 to LCG09, PC overview | Reading time: more scroll in LCG07 and the PC overview, pauses in LCG03/04, 06, 07, 08 and 09. The LCG06 closing title appears again. LCG09 contact texts rest at full brightness. LCG09 key names stand off the keys. LCG07 credential values and tags are animated. Phone: the LCG06 figures and the LCG08 overview stand in the middle | Yes: every text measured while scrolling the whole page at 1440 × 900, forwards and mostly backwards; most sections at 390 × 844. 105 pictures at 1440 × 900, 67 at 390 × 844, 22 at 375 × 667, 6 at 1366 × 768, 20 with reduced motion. Tablet and 200 % zoom not checked |
| 2026-12-26 | LCG03 to LCG09 | Topic navigation in the middle at the top of every section and of the PC, the same styles as inside the PC (`phase00/SectionNav.jsx`). LCG09: it replaces the three buttons at the top right. "Skip to products", "View contract" and the product counter stand one row lower. Hidden below 1280 px | Yes: every topic clicked at 1600 × 800 and 1280 × 720. Reduced motion not checked |
| 2026-12-26 | LCG01 to LCG07, LCG09, desk, PC, footer | Buttons in one modern style at the owner's request (section 4, row 14): no pills, no underlined text buttons, line icons instead of typed arrows, 500 weight and button size everywhere. LCG05 keeps the product colour on its main button. LCG08 has no buttons of its own. Wording unchanged | No |
| 2026-12-26 | LCG09 opening | No typing and no flying light (owner's request): label, title and paragraph come in as in section 5, in the shared sizes, centered above the keyboard, the title on one line. It comes in while the camera is still moving in from the desk (`Text` in `DeskZoom.jsx`). The keys light up in one melt, the opening is shorter to scroll, and the topic navigation shows here too | Yes: click on the keyboard at 1917 × 919, forwards and backwards; at rest at 1280 × 720 and 1600 × 800. Phones and reduced motion not checked |
