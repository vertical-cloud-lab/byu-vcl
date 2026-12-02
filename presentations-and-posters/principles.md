# Principles for lab posters and talks

Distilled from three talks and one template collection (details and licences in
[`sources/`](sources/)):

- **D**: Jean-luc Doumont, *Creating effective slides: Design, Construction, and Use in Science*,
  Stanford, 2013 ([video](https://www.youtube.com/watch?v=meBXuTIPJQk), [notes](sources/doumont-2013-creating-effective-slides/notes.md))
- **M1**: Mike Morrison, *How to create a better research poster in less time*, 2019
  ([video](https://www.youtube.com/watch?v=1RwJbhkCA58), [transcript](sources/morrison-2019-betterposter/transcript.md))
- **M2**: Mike Morrison, *How to create a WAY better research poster in less time*, 2020
  ([video](https://www.youtube.com/watch?v=SYk29tnxASs), [transcript](sources/morrison-2020-betterposter-gen2/transcript.md))
- **OSF**: Morrison's [#betterposter templates and teaching slides](https://osf.io/ef53g/) (CC0),
  including the speaker notes inside the templates

Timestamps such as `M1 11:38` link into the transcripts and videos. The templates in
[`poster-template/`](poster-template/) and [`slide-template/`](slide-template/) apply these
rules, and their `build.py` checks the ones a script can check.

The rules were then checked against the research literature, with Edison and by hand
([`literature/`](literature/README.md), December 2026). Each rule in §2 ends with what the evidence
says: **tested** (experiments or field studies of the advice itself), **supported** (strong
evidence from neighbouring settings, mostly multimedia-learning experiments with students),
**qualified** (the evidence backs a narrower version, given), **theory** (a sound mechanism, not
tested for posters or talks) or **untested**. Author–year citations are listed in
[`literature/README.md`](literature/README.md).

## 1. The idea under all of it

**Communication succeeds when the audience gets the message, not when you have said
everything.** Doumont defines effective communication as getting the audience to *pay attention to,
understand, and be able to act upon* a maximum of messages, given constraints (D 15:32–17:52).
Morrison's version is a poster session's arithmetic: hundreds of posters, a few hours, and an
audience of foragers with limited time and energy (M2 5:48–10:46). Either way, the scarce resource is
the audience's attention, so design is the job of **directing attention** (OSF slide 32: "Design isn't
about making things look pretty. It's about directing attention.").

That gives one test for every element on a slide or poster: *does it help this audience get this
message?* If not, it's noise, however true, hard-won or pretty it is.

> "Perfection is achieved not when there is nothing more to add, but when there is nothing left to
> take away." (Saint-Exupéry, paraphrased at M1 11:38. D's closing slide says it with Boileau: "And
> sometimes add; but oft'ner take away", D 56:13.)
>
> "When it looks too simple to represent the amount of time you put into it, you're done."
> (OSF slide 32)

## 2. Rules shared by slides and posters

1. **Know your message before you design, and write it as a sentence.** A topic ("Results",
   "Hyperparameter optimization of CrabNet") is not a message. A message is a claim the audience can
   repeat: "Bayesian optimization tuned 23 hyperparameters at once and cut error by 12%". On a slide
   it goes in the title area (D: "State the message in the title area", 32:35–34:59). On a poster it is the
   main finding in the centre (M1 11:59–13:53).
   *Evidence: tested, modest.* Sentence headlines improved recall and comprehension of lectures, mostly
   in studies by the approach's own group (79% against 69% recall; d ≈ 0.8 in the one randomised journal
   study), and sentence headings did the same on posters (Wolfe et al. 2025). The one poster trial
   found the key message learned better, but not the topic as a whole (Lewis et al. 2025).
2. **Adapt to the audience** (Doumont's first law, D 18:52: "communication is not about you, it's
   about them"). Write for the smart colleague from another
   subfield, in plain language. Plain, conversational language is processed faster than formal
   language, and jargon is the first thing that fails at a distance (M1 13:22–13:53, M2 11:53–12:16;
   OSF slide 29: "Plain language is interpreted faster").
   *Evidence: supported.* Jargon disrupts reading and lowers engagement even when it's defined
   (Shulman et al. 2020, N = 650), papers with more jargon in title and abstract are cited less
   (Martínez & Mammola 2021), and a conversational style improves learning (retention d = 0.30,
   transfer d = 0.54; Ginns, Martin & Marsh 2013). Needless complexity, not precise terms, is the
   problem (Oppenheimer 2006).
3. **Maximise the signal-to-noise ratio** (Doumont's second law). Remove what doesn't carry the
   message: logos on every slide, decorative backgrounds, borders, gridlines, repeated titles,
   unneeded significant figures, the third example. Worst of all is anything that moves: the
   audience watches the effect instead of the content (D 20:13–21:41). Nothing is neutral, because
   the audience processes everything you show, so noise costs attention the message needed (D 22:44).
   *Evidence: supported in general, untested in particulars.* Interesting but irrelevant material
   lowers learning (g ≈ 0.33, more when it stays on screen; Sundararajan & Adesope 2020). No
   experiment isolates logos, footers or templates.
4. **Use effective redundancy** (Doumont's third law). Say the message more than once, in different
   ways and channels, so it survives a lapse of attention. The slide should make its point to someone
   who can't hear you, and your words to someone who can't see the slide (D 24:40–25:47). The poster's
   centre should work for a passer-by, its sidebars for someone who stops while you're away, and you
   for the rest.
   *Evidence: qualified.* Short written text with speech helps, especially for novices and
   non-native listeners: a sentence headline, key terms and labels (Adesope & Nesbit 2012; Yue, Bjork
   & Bjork 2013). Full text that duplicates what you say hurts, and dense slides make people miss what
   is only spoken (Mayer, Heiser & Lonn 2001; Wecker 2012). So the two channels carry the same
   message in different forms: never paragraphs read aloud.
5. **Need to know before nice to know** (inverted pyramid; OSF slide 29). Lead with the conclusion
   and make it the biggest thing. Details go lower, smaller, to the side, in the handout or behind the
   QR code. Ranking by importance, not by IMRaD order, is the whole design.
   *Evidence: tested for the main message.* Billboard posters get the finding across better
   (Lewis et al. 2025; Oronje et al. 2024); attendees then miss the methods, so keep them visible.
6. **Control the reading order with hierarchy.** Size, weight, position and contrast decide what is
   read first (OSF teaching slide 13: "You will read this first … then this one … and this last").
   Eye-tracking heat maps of billboard-style posters cluster on the finding; on wall-of-text posters
   they scatter (OSF teaching slides 16–18, unpublished, method not stated).
   *Evidence: supported.* Cueing what matters improves learning (g ≈ 0.4 over 103 studies; Schneider
   et al. 2018), mostly for non-experts. The only published poster eye tracking is a 13-person pilot
   (Pfosser & Morrison 2024).
7. **One font family; weights for hierarchy.** Left-align anything longer than two lines: centred text
   reads slower (OSF slide 15). Align everything to one or two axes (D: "Foresee sharp alignment axes,
   just one or two", 39:07–39:51).
   *Evidence: qualified.* Left-aligned, ragged-right text reads faster than justified (Trollip & Sales
   1986; Ling & van Schaik 2007); centred against left is tested only on road signs. Serif or
   sans-serif makes no difference to legibility (Arditi & Cho 2005), so one family is for a calm
   hierarchy, not legibility. Size type for the distance: x-height ≥ 0.2° of view (Legge & Bigelow
   2011), so 28 pt reads fluently to about 1.5 m and 125 pt to about 6.5 m.
8. **Colour carries meaning, not decoration.** One accent colour for what matters, grey for the rest.
   On posters, keep the sidebars black and grey so the centre wins (OSF template notes). Choose the
   accent from the key figure or the mood of the finding rather than defaulting to the school colours
   (M1 description, correcting the colour advice in the video).
   *Evidence: supported* as signalling (rule 6); pleasant colours and friendly faces also improve
   learning a little (d ≈ 0.3–0.4; Brom, Stárková & D'Mello 2018). Colour for the finding's mood is
   untested.
9. **Figures are evidence, so give each one a job.** One message per figure, labels on the data
   (no legend to decode), big type, and text connected visually to what it describes (D: "Connect
   text items visually to pictures", 41:10–42:30). Figures made for a paper almost always need a
   poster or slide version.
   *Evidence: supported.* Words placed next to what they describe beat separate legends and text
   blocks, one of the steadiest results in multimedia learning (g = 0.63; Schroeder & Cenkci 2018).
10. **Don't fill space; conserve it.** If it doesn't fit, cut rather than shrink (OSF Layout FAQ: "If
    you're trying to put so much into that bar that it doesn't fit, they won't have time to read it
    anyway … cut cut cut. Instead of trying to fill space, you're trying to conserve space").
    *Evidence: supported* for attention and ratings: experts' favourite posters carried 326 words/m²,
    their least favourite 782 (Goodhand et al. 2011), and wordiness was the strongest mark against a
    poster in ratings of 378 (Khadka et al. 2024).
11. **Use images you own.** Film stills, franchise art and other people's figures are someone's
    copyright, and lab posters and slides end up published online. Draw your own, use the lab's
    photos, or cite and use openly licensed material.

## 3. Posters: the #betterposter approach

**The problem** (M1 0:16–6:12, M2 0:00–1:25). Poster sessions are meant to be "a big social
knowledge update for the whole field", but the standard poster is the paper pasted onto a board:
title, author list, then a wall of text. Presenters stand next to it waiting for someone to stop;
attendees walk past dozens of identical walls, can't tell in passing what any of them found, and
leave having learned a couple of things. The design process makes it worse: we start from the
paper, copy sections in, and spend hours on formatting (M1 6:12–8:50). Even polished infographic
posters commit "the cardinal sin": they expect people to come up close and read them (M1 8:49–9:30).

**The goals** (M1 10:47–11:31): *maximise insight* (an attendee could take in what every poster in the
session found in under 50 minutes), *keep the good stuff* (details stay available for people who stop) and *make it easy* (a
template, so it takes less time than the old way).

**The anatomy** (OSF slide 6, [template render](sources/osf-betterposter/renders/original-layout-slide-06.jpg)):

| Region | Holds | Rules |
| --- | --- | --- |
| **Centre: main finding** | The finding as one plain-English sentence; the 2–5 key words in a heavy weight; one key figure; the QR code | ~125 pt at 54 × 36 in; left-aligned past two lines; colour lives here |
| **Left: silent presenter** | Formal title (small), presenter, background as "who cares?", 3–4 method steps, essential results | ≥ 28 pt, and enlarge to fill rather than add words; black/grey only |
| **Right: ammo bar** | Extra graphs, tables, caveats, references, authors, logo | for you and for the people who stop to ask; "keep it messy" |
| **QR code** | Links to the paper (and poster, code, video) | label it with what you get: "Take a picture to download the full paper" |

**Design for the reader you actually get** (M2 4:20–5:46). Desire paths across a lawn tell a
designer where to pave, not where to put up signs. Scientists picture their reader as a brilliant
judge who will take in the whole poster and note what's missing. The real reader is "Dummy": lazy,
distracted, after the most reward for the least effort, but also open, in a mood for something
new or funny.

**Why it works: information foraging** (M2 5:48–10:46). Attendees behave like foragers choosing which
patch to visit. They follow *information scent* (cues that a patch holds what they want) and avoid
*interaction cost* (effort to extract it). A wall of text has weak scent and high cost, and
under time pressure that combination breeds a negative attitude: poster fatigue (M2 10:05–10:32).
So the design goals are low interaction cost, low cognitive load, strong information scent and
"some unexpected fun stuff" (M2 10:33). Morrison's golden rules (M2 19:17–19:25): **#1 Don't put
things on your poster that people will ignore. #2 People will ignore most things.**

How far to trust the theory: information foraging, scent and interaction cost were worked out for
people browsing documents and websites (Pirolli & Card 1995; Chi et al. 2001), and the "negative
attitude" result comes from an experiment on websites (Moody & Galletta 2015). A poster session is a
good analogy, but it hasn't been tested there. The capacity limit is real and tighter than M2's
"seven, plus or minus two" (6:36): working memory holds about four chunks (Cowan 2001).

**Easy mode, challenge mode, next level** (M2 10:45–19:10).

- *Easy mode* (10:48): keep your usual poster and replace the title with the finding, even if
  that's just the last sentence of the abstract. A title's only job is information scent, and now
  the poster teaches everyone who walks by, not just the few who stop.
- *Challenge mode* (11:38–16:20): design for the five seconds people actually give it. Write the
  finding as one short sentence in casual language. Add an image that can be read at walking pace,
  often a notional one, since most real data is too slow. Choose colour, type and imagery to
  trigger an emotion that fits the finding, rather than defaulting to the school's colours. Then add
  something that surprises and delights (13:22). One insight that lands beats a thousand that
  don't, and people who do stop arrive with a better question. For what they see once they've
  stopped, he offers the v1 sidebar, the *hero figure* layout (15:57), and *the presenter*: a few big
  key figures, each with a punchline written on it.
- *Next level* (16:20–19:10): under 30 seconds of content, readable from a distance, so people
  move along as they do in a museum. Examples are a fast data visualisation like the warming
  stripes (OSF slide 5) or a 30-second story. Credits go at the bottom, as on a film poster.

**Evidence, and its limits** (sources and numbers in [`literature/`](literature/README.md)). Morrison
places #betterposter at "theory-informed, tested", not "replicated" (OSF teaching slide 12), and
that is still fair. None of the sixteen studies his video cites tests a poster; they are the theory
the design was built from. The tests since then are one randomised trial, field surveys and small
experiments:

- In the one randomised trial, 94 family-medicine conference-goers saw the same case report as a
  traditional poster or a #betterposter. The #betterposter group scored better on the two questions
  about its question and conclusion, and no better on the topic overall (Lewis et al. 2025).
- At two conferences, attendees preferred billboard posters for getting the main message (82%)
  and for looks, but preferred IMRaD posters for details and rigour (67%). Presenters at billboard
  posters reported more interaction (4.2 against 3.7 of 5; OSF slide 19) but saved no preparation
  time (Oronje, Morrison et al. 2024, preprint).
- In an online survey of 493 conference-goers, #betterposter was rated easiest to learn from (4.0 of
  5, against 2.9 for a traditional poster; Wells et al. 2023, the source of OSF slide 24).
- At the 2023 Cochrane Colloquium, posters on a minimal, accessible template drew somewhat more
  engagement than traditional ones (p = 0.054; Messina et al. 2024).
- Full-sentence section headings raised undergraduates' comprehension of a poster (18.4 against
  17.2 of 20). Engineering faculty preferred them to both IMRD and #betterposter, and #betterposter
  split them: some loved it, some never wanted to see it again (Wolfe et al. 2025).

- In a lab eye-tracking pilot (13 academics, 20 s per poster), cutting content pulled the gaze to
  the main parts, and Generation 2's "presenter" layout best matched top-left-first reading
  (Pfosser & Morrison 2024). OSF slides 16–18 don't say where their heat maps come from.

So the finding-first centre gets the message across and people like it; whether it teaches more
overall is not shown. The steady complaint is missing methods and rigour, which the silent
presenter has to answer. The case against the old format is stronger: at a meeting of 1,800,
fewer than 5% of delegates read any of seven traditional posters that were watched, and experts
phoned two weeks later recalled little even of the prize-winner (Goodhand et al. 2011). One
respondent named the one advantage of old
formats: "I know WHERE to look for extra information" (slide 24), which argues for keeping a
consistent template rather than inventing a new layout each time.

**Template rules worth remembering** (OSF speaker notes):

- Keep text inside the gutter guides. Body text never below 28 pt; if there's room, increase the
  size until the space is full.
- *Added from the research:* write the silent presenter's headings as sentences that state each
  section's point ("Weighing powders by hand limits how many recipes we can test", not
  "Background"), and make the
  methods visible: design, sample size and one honest limitation. Attendees' main complaint about
  billboard posters is missing methods and rigour (Oronje et al. 2024), and sentence headings
  improved comprehension (Wolfe et al. 2025).
- No colour in the sidebars except in figures.
- Never split an author's name over two lines. Bold the first names of authors presenting in person.
- If your graph or picture is the finding, move the QR code to the silent presenter and give the
  figure the centre (Layout FAQ).
- QR codes: use a generator whose links don't expire. A link page (paper, poster PDF, contact) can
  sit behind one code.
- Portrait layouts put the takeaway in a top band and add a limitations box (OSF portrait template;
  teaching slide 7).

## 4. Slides: Doumont's approach

All of this is in the [notes on the lecture](sources/doumont-2013-creating-effective-slides/notes.md),
with his slides.

**Why most slides fail** (D 25:52–28:40). Everyone agrees slides carry too much text, and they still
do, because slides are made to be three things at once: the speaker's notes, the written report, and
something put together in a hurry from material pasted in from elsewhere. Slides are for the
audience, during the talk. Keep your notes to yourself, and turn the report into a handout. A bad
slide is worse than no slide, because it's noise (28:29).

**Planning comes first** (D 29:02–32:34). Asked at 9 a.m. for a talk at 1 p.m., skip the slides and
spend the morning on what matters: *plan* (who, how many, what they want, how long, which room),
*structure* (one sheet of paper: attention-getter, need, task, main message, preview, main points,
review, conclusion, close) and *practise* at least once. Slides are optional, a form of redundancy.
If you make them, build the message tree first (main message, main points, subpoints): in a first
approximation, **one subpoint, one message, one slide** (32:11).

**Constructing a slide** (D 32:35–45:30, a bulleted conference slide redesigned step by step):

- **State the message in the title area, as a full sentence**: the *so what*, not the *what*
  ("Evolution of the number of candidates, 1989–2012" tells the audience nothing the graph doesn't).
  The title area is the most visible part of the slide, so it should hold the most important thing
  (32:35–34:59).
- **A template formats content; it doesn't add any.** No logo, footer, date or band of colour: with no
  content, the slide should be empty (35:55–37:35).
- **Start from the message, not from a bulleted list.** Lists come first by habit, the graph then
  suffocates the slide, and the title is an afterthought (37:05–37:35).
- **Left-align the title and break its lines by hand**, keeping together what goes together (38:21–39:07).
- **One or two sharp alignment axes**: everything starts on them. A second axis to the right keeps
  short items from leaving the slide lopsided (39:07–39:51).
- **Maximise the signal-to-noise ratio in the graph**: give each end of an axis a reason, add tick
  marks only when needed (two values define an axis), and drop the grid, the separate legend and
  rotated text (34:59–35:35, 40:04–41:05).
- **Connect text visually to the picture.** Each bullet moves onto the graph (a value on the axis, a
  label on the curve) or leaves the slide for the paper. Think whiteboard, not report (41:10–42:30).
- **Logo on the title slide only**, and perhaps again on the last (42:42–43:30).
- **A wallpaper slide for questions**: just the logo, beside you while you answer (43:37).
- **A handout, not the slideshow.** If you give slides, print them six per page, which also tests
  readability. Legal mentions and branding go on the handout page, outside the slides (44:09–45:30).

**Using slides** (D 45:33–54:40):

- **Practise at least once without slides.** If your computer died as you began, could you still give
  the talk? If not, you're a "museum guide explaining paintings" (46:13–47:16).
- **Transitions anticipate the next slide.** Raise the question the next slide answers, *then* press
  the key. Stay one slide ahead in your head (47:35–48:59).
- **Point with your hand, next to the screen, not with a laser.** The dot wanders, and when you let go
  the audience stays on the screen. With your hand and eyes you send them to the slide and bring them
  back to you. Face the audience; "eye contact begins in the feet" (49:03–52:26). *Evidence:* an
  instructor's pointing and gaze toward the content help learners in video lectures (Pi, Hong & Yang
  2017; Stull, Fiorella & Mayer 2021); hand against laser has never been compared.
- **Be defensive.** If the point depends on pointing at something, build that emphasis into the slide
  itself (53:56).

**His closing summary** (D 54:43–56:57): for an effective talk, optimise your slides. *Do slides
right, or not at all*: first plan, structure and practise. *With each slide, convey one message*:
state it verbally, develop it visually, and check before the talk that every title is a full
sentence. *Be concise, both verbally and visually*: ask what you can remove, starting with the
template (his slide quotes Boileau: "And sometimes add; but oft'ner take away").

**From the questions** (D 58:59–62:30): match the background to the light in the room (light, with
today's projectors; a dark background means inverting every graph too). Leave off slide numbers
unless the audience will need them, as at a thesis defence, and then put them in a dark band outside
the content.

**What the research adds** ([`literature/`](literature/README.md) §5). Use a light background in any
room: dark text on light is read better in darkness and in office light alike (Buchner & Baumgartner
2007; Dobres, Chahine & Reimer 2017). Keep slide text to the message sentence, key terms and labels:
students given text-heavy slides missed more of what was only spoken (Wecker 2012; Savoy, Proctor &
Salvendy 2009), and bullet-by-bullet builds did worse than static slides in one study. Don't strip
slides to pictures, either. Conference-goers with hearing, language or processing needs rated
text-and-image slides above image-only TED-style slides, and 42% follow talks by reading the slide
text (Wells et al. 2023). Share the slides or handout before the talk, and caption the recording.
Rehearsing in front of people predicted better student speeches (Menzel & Carrell 1994).

## 5. Where the sources pull in different directions

- **Humour and on-theme imagery.** Morrison encourages fun backgrounds, hat icons and memorable
  visuals (OSF slides 8–10, M2 challenge mode). Doumont would ask whether each one carries the
  message. Both are right: an image that *encodes the finding* (the hat) is signal; an unrelated
  pop-culture image is noise that competes with the finding, as in both lab posters
  ([reviews](reviews/)).
- **How much text belongs on a slide.** Doumont's slides carry a full-sentence message and little
  else. A poster's silent presenter deliberately carries a few hundred words. The difference is the
  medium: a talk has you as the second channel, while a poster has to work when you aren't there.
- **Colour.** Morrison retracted his colour advice after publishing M1 (see the video description).
  Pick colours to fit the finding's mood or to echo the key figure, then keep everything else neutral.
- **Dark backgrounds.** The #betterposter centre is a dark block, while Doumont prefers light slides
  in a lit room and warns that a dark background means inverting every graph (D 58:59–60:07). The
  dark centre works because it holds one sentence and one simple figure, made for it (transparent
  background, light lines). Reading research favours dark text on light everywhere, most of all for
  small text (Buchner & Baumgartner 2007; Piepenbrock, Mayr & Buchner 2014), so keep the dark block
  for very large type and use a light background for talks and for anything small.
- **Redundancy.** Doumont's "effective redundancy" and the multimedia-learning redundancy effect
  sound opposed and aren't. Short on-screen text with speech helps (a sentence headline, key terms,
  labels); the same full text on screen and in your voice at once hurts (Adesope & Nesbit 2012;
  Mayer, Heiser & Lonn 2001). Doumont's slides, a sentence and a picture, are on the right side of
  that line.
- **Surprise and delight.** Interesting but irrelevant additions reliably lower learning (the
  seductive-details effect; Sundararajan & Adesope 2020), while pleasant colours and friendly faces
  that serve the content help a little (Brom et al. 2018). Nobody has tested humour on posters. So
  Morrison's fun must carry the finding, which is the line drawn in the first bullet above.
- **Billboard or sentence headings?** In the one independent comparison, engineering faculty
  preferred a conventional poster with full-sentence headings to both IMRD and #betterposter, and
  #betterposter split them (Wolfe et al. 2025). The two combine: keep the billboard centre for the
  passer-by, and write the silent presenter's headings as sentences, as the powder-doser poster
  already does ([reviews](reviews/)).
- **Evidence.** Neither approach has been tested as well as its advocates would like: the slide
  rules rest on classroom experiments, the poster rules on surveys and theory
  ([`literature/`](literature/README.md)). Treat the rules as strong defaults with reasons attached,
  and test them (a hallway test: show the poster for five seconds and ask what it found).

## 6. Checklists

**Poster** (the [poster skill](../.claude/skills/poster/SKILL.md) runs these):

- [ ] The centre states the finding as one plain-English sentence (≤ ~25 words, key words bold),
      readable from 3 m
- [ ] The first thing the eye lands on is the finding, not a picture, title or logo
- [ ] Silent presenter: ≥ 28 pt, black/grey, readable in under a minute
- [ ] Every figure has a poster version: one message, direct labels, ≥ 28 pt
- [ ] One font family, one accent colour, one or two alignment axes
- [ ] QR code is permanent, labelled, and scans from 1 m on a phone
- [ ] Author names unbroken; in-person presenters' first names bold
- [ ] Silent presenter headings are sentences stating each section's point, not "Background" or
      "Results"; methods show design and sample size; one limitation is stated
- [ ] All images are yours or licensed for reuse
- [ ] `build.py` reports no errors
- [ ] Hallway test: shown it for five seconds, a colleague can repeat the finding

**Talk** (the [slides skill](../.claude/skills/slides/SKILL.md)):

- [ ] Main message in one sentence; message tree drawn before any slide exists
- [ ] Every slide title is a message sentence; read in order, the titles tell the story
- [ ] Each slide's body is evidence for its title, labelled directly, ≤ ~40 words; nothing on it
      you will read aloud word for word
- [ ] Light background; text readable from the back row
- [ ] No logo, footer or decoration after the title slide; a map slide at transitions
- [ ] A wallpaper slide for Q&A and a handout for details, shared before or right after the talk
- [ ] Rehearsed out loud, with time to spare, and at least once without the slides
- [ ] At every slide you know what the next one is, and each transition sets it up
- [ ] Emphasis is built into the slides, so pointing from beside the screen (hand, not laser) is enough
