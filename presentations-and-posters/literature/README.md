# What the research says about the principles

[`principles.md`](../principles.md) was first written from two practitioners: Doumont's lecture
and Morrison's #betterposter videos and templates. This folder checks those rules against the
research literature: the studies Morrison cites, the studies that have since tested billboard
posters, and the experimental work on slides and multimedia learning. It records what each rule
rests on, so the rules can be weighed and updated as evidence arrives.

Searched 2 December 2026 ([#492](https://github.com/vertical-cloud-lab/byu-vcl/issues/492)):

- **Edison** (PaperQA3, high effort), two questions: [posters](edison/posters/query.md) and
  [slides](edison/slides/query.md). The answers, references and trajectories are in [`edison/`](edison/).
- **By hand**: every link in the research list in the description of Morrison's Generation 2 video
  (M2), resolved through Crossref, OpenAlex, the Internet Archive and the publishers' pages; studies
  of billboard posters found by searching for "#betterposter", "billboard-style poster" and the
  people involved; and the experimental and meta-analytic literature on slides and multimedia
  learning. Every citation below was checked against Crossref or the publisher's page. Numbers come
  from the full text where it was open and from the abstract otherwise; entries read only as an
  abstract say so.

**Verdicts** used below: **tested** (direct experiments or field studies of the advice, in posters
or talks), **supported** (strong evidence from neighbouring settings, mostly multimedia-learning
experiments with students), **qualified** (evidence supports a narrower or different version of the
advice), **theory** (plausible mechanism, not tested for posters or talks) and **untested**.

## 1. The research list behind #betterposter (M2's video description)

Morrison marks each cited idea in M2 with a sound effect or "Citation!" and lists the links in the
video's description. Resolved, they are:

| Idea in M2 | Source cited | What the source is | What it supports |
| --- | --- | --- | --- |
| Walls of text are ineffective (0:40–1:03) | Rowe & Ilic 2015, *FEBS J* 282:3661 ([doi](https://doi.org/10.1111/febs.13383)) | Commentary: posters are "an outmoded and inefficient means of disseminating research" | Opinion from the main poster researchers |
| | Ilic & Rowe 2013, *Health Info Libr J* 30:4 ([doi](https://doi.org/10.1111/hir.12015)) | Review of 15 studies of posters as an educational intervention, mostly before/after designs; none compared posters with other formats | That nobody has shown posters transfer knowledge well, not that walls of text fail |
| | Palmisano, Truman & Parker 2018, ISMPP annual meeting slides, MedThink SciCom ([archived PDF](https://web.archive.org/web/20240702031623/https://medthink.com/pdfs/predictive-analytics-for-effective-poster-design.pdf)) | Industry talk: 16 poster handouts run through attention-prediction software that simulates the first 7.5 s of eye tracking. No human viewers. Its advice: short headlines, call-out boxes, graphs over tables, white space, one high-contrast accent colour | Weak. It opens with the "8-second human attention span, shorter than a goldfish" figure, which has no traceable study behind it ([BBC, 2017](https://www.bbc.com/news/health-38896790)). Don't repeat that figure |
| Presenters cram to look rigorous: prove-performance motivation (4:51) | Wikipedia, *Goal orientation* | Encyclopedia page | Concept only |
| Attendees arrive open to novelty (5:32) | Woo et al. 2013, *J Pers Assess* 96:29 ([doi](https://doi.org/10.1080/00223891.2013.806328)) | Psychometrics of the openness-to-experience trait and its facets, including tolerance | Doesn't address posters or attendees |
| Information foraging theory (5:46) | Pirolli & Card 1995, *CHI '95*, 51 ([doi](https://doi.org/10.1145/223904.223911)) | Foraging model of people browsing document collections | Theory from information retrieval; the analogy to poster sessions is untested |
| Limited capacity: "seven things, plus or minus two" (6:36) | Mattarella-Micke & Beilock 2012, encyclopedia entry ([doi](https://doi.org/10.1007/978-1-4419-1428-6_603)); Saaty & Ozdemir 2003, *Math Comput Model* 38:233 ([doi](https://doi.org/10.1016/S0895-7177(03)90083-5)) | An encyclopedia entry and a decision-theory argument about pairwise comparisons | The point stands, but the number is out of date. Working memory holds about **four** chunks ([Cowan 2001](https://doi.org/10.1017/S0140525X01003922)), which makes his case stronger |
| Minimise cognitive load (7:06) | A Medium post on cognitive psychology in UX | Blog | See cognitive load and coherence in §3 |
| Information scent (8:16) | Chi, Pirolli, Chen & Pitkow 2001, *CHI '01*, 490 ([doi](https://doi.org/10.1145/365024.365325)) | Computational model of web users following scent | Web navigation |
| Interaction cost (9:00) | Nielsen Norman Group, "Interaction cost: definition" (2013) | Usability definition | Concept only |
| High interaction cost + weak scent + time pressure → negative attitude (10:14) | Moody & Galletta 2015, *J Manag Inf Syst* 32:192 ([doi](https://doi.org/10.1080/07421222.2015.1029391)) | Experiment on websites: strong scent lowered stress and improved performance and attitudes under time limits | The mechanism, for websites; extrapolated to posters |
| Conversational language is clearer than formal language (11:57) | Nielsen Norman Group, "Plain language is for everyone, even experts" (2017) and "Legibility, readability, and comprehension" (2015); Richardson & Swan 2003, *J Asynchronous Learn Netw* 7(1):68 ([IDEALS](http://hdl.handle.net/2142/18713)) | Usability articles; a correlational survey of 97 online-course students (social presence correlated with *perceived* learning) | Weak as cited. The experimental evidence is stronger: see plain language in §3 |
| Elaboration and memory (12:40) | Wikipedia, *Elaborative encoding* | Encyclopedia page | Well established in memory research |
| Affective working memory (12:55) | Mikels & Reuter-Lorenz 2019, *Perspect Psychol Sci* 14:543 ([doi](https://doi.org/10.1177/1745691619837597)) | Theoretical review: feelings can be held in working memory | Doesn't test whether emotional design helps learning. Emotional-design meta-analyses do (§3, rule 8) |
| A richer retrieval cue for people who stop (14:54) | Brooks 2012, encyclopedia entry ([doi](https://doi.org/10.1007/978-1-4419-1428-6_1032)) | Encyclopedia entry | Concept only |
| "Creating mental pictures reduces cognitive load" (the example poster, 11:43 and 13:59) | Leutner, Leopold & Sumfleth 2009, *Comput Human Behav* 25:284 ([doi](https://doi.org/10.1016/j.chb.2008.12.010)) | 111 tenth-graders reading a science text: imagining lowered cognitive load; drawing lowered comprehension (d = −0.37) | The content of the example poster, not evidence about posters |

Plus Stephanie Evergreen's data-visualisation site and the Nielsen Norman Group's article index.

**In short**, none of the sixteen links tests a poster design. They are the theory the design was
built from: information foraging and cognitive load, both well founded in their own fields. Morrison
says as much: his teaching deck places #betterposter at "theory-informed, tested", not
"replicated" (OSF teaching slide 12).

## 2. Studies that test billboard posters

| Study | Design | Result | Caveats |
| --- | --- | --- | --- |
| **Oronje, Morrison, Suharlim, Folkman, Glaude-Hosh & Jeisy-Scott**, "Billboard-style posters preferred overall at two conferences, but should include more methods and limitations", Qeios preprint v2, 2024 ([doi](https://doi.org/10.32388/P7N5BO.2)) | Two field surveys. Study 1: iHEA Immunization Economics pre-conference 2019, all 41 posters billboard-style, 59 respondents (26 presenters). Study 2: CDC Laboratory Science Symposium 2020, 68 posters (33 billboard, presenters chose), 95 respondents (62 presenters, 33 attendees) | Billboard preferred for ease of understanding the main message (82% of attendees) and visual appearance (58%); **IMRaD preferred for details and rigour (67%)**. Presenters rated interaction higher with billboard posters (4.19 vs 3.71 of 5, t(60) = 2.06, p = .04): this is OSF teaching slide 19. No difference in preparation time (median 5 vs 6 h) or in productive discussion | Self-report; not randomised; preferences tested against a uniform one-third split; Morrison is a co-author; preprint. The authors' own conclusion is in the title: add methods and limitations |
| **Wolfe, Reineke & Lott**, "Comparative study of scientific research poster design favors complete assertion headings and no abstracts over other formats", *IEEE Trans Prof Commun*, 2025 ([doi](https://doi.org/10.1109/TPC.2025.3529094); [preprint](https://doi.org/10.31234/osf.io/n4qf3_v1)) | Study 1: 25 undergraduates, block-randomised within-subject, posters with full-sentence ("complete assertion") headings vs short topic headings, then a comprehension quiz. Studies 2a/2b: 22 people from an engineering-education conference's poster sessions and 15 mechanical-engineering faculty rated three formats: assertion headings, IMRD + abstract, #betterposter | Sentence headings raised comprehension (18.4 vs 17.2 of 20, p < .05) and 21 of 25 preferred them. Educators rated assertion headings and #betterposter equally easy to understand (3.8 and 3.8 of 5) and both easier than IMRD + abstract (3.1). Faculty preferred assertion headings over both; **#betterposter was the most polarising format** ("Absolutely love it!" against "I wish to never see a 'Better Poster' template for as long as I live") | Small samples; ratings rather than performance in Studies 2a/2b. Independent of Morrison |
| **Messina, Wells, Morrison, Hannan, Evans & Faulkes**, "From complexity to clarity: real-world performance of an accessible poster template", ISMPP EU 2024 poster ([figshare](https://doi.org/10.6084/m9.figshare.24948570.v2)) | Cochrane Colloquium 2023: three observers counted engagements (≥ 10 s viewing, talking, photos, QR scans) at 93 posters (40 on the organisers' accessible template, 41 traditional, 12 other); surveys onsite (n = 29, 13) and online (n = 284) | Trend to more engagement on template posters (p = 0.054); 13 of the 19 posters with < 1 engagement per 10 min were traditional; 46% of posters named most memorable used the template; > 90% online found template posters easier or comparable | Observational; poster position and topic not controlled; the authors list sample size, responder bias, familiarity and position as limits |
| **Wells, Faulkes, Hannan, Messina, Morrison, Petersen, Robertson & Strother**, "Are conference presentations accessible?", ISMPP EU 2023 poster ([figshare](https://doi.org/10.6084/m9.figshare.21892881.v5)) | Online survey, 493 respondents (57% with ≥ 1 accessibility need) | Rated ease of learning: #betterposter 4.0, two infographic posters 3.8 and 3.7, traditional 2.9 of 5. This is OSF teaching slide 24. They asked for less clutter (71%), bigger text (48%), plain language (42%). **For talks, they rated traditional slides mixing text and images (3.5) above TED-style talks with few, mostly-image slides, and above panels (2.8 and 3.0)**, used slide text to follow talks (42%) and wanted slides before or recordings after (≥ 60%) | Self-selected survey; ratings of example designs |
| **Faulkes**, "The 'wall of text' visual structure of academic conference posters", *Front Commun* 8, 2023 ([doi](https://doi.org/10.3389/fcomm.2023.1063345)) | Content analysis of award-winning posters from one large society over five meetings | About three-quarters use IMRD sections and two-thirds columns; few follow graphic-design best practice, so many are walls of text | Shows how common the problem is, even among winners; tests no alternative |

Not found: a randomised test of billboard posters measuring what passers-by learn, or any
published account of the eye-tracking heat maps on OSF teaching slides 16–18 (how many viewers,
how long, recorded or simulated). Oronje et al. list naturalistic measurement as the main open
problem.
