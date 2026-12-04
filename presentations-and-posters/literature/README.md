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
| **Lewis, Feola, Watson, Kvatum & Silver**, "BetterPoster: knowledge transfer by poster design: a randomized controlled trial", *PRiMER* 9:52, 2025 ([doi](https://doi.org/10.22454/PRiMER.2025.182427)) | The only randomised trial: 94 family-medicine conference attendees, randomised to a traditional (48) or #betterposter (46) version of the same case report, no presenter; 5-item pretest, 10-item post-test | **No difference on the 10-item test** (6.83 vs 7.33, p = .22). On the two items about the case's question and conclusion, #betterposter viewers scored higher (1.75 vs 1.45, F(1,91) = 8.00, p = .006) | One poster pair; viewing time not recorded; pretest scores differed between arms |
| **Oronje, Morrison, Suharlim, Folkman, Glaude-Hosh & Jeisy-Scott**, "Billboard-style posters preferred overall at two conferences, but should include more methods and limitations", Qeios preprint v2, 2024 ([doi](https://doi.org/10.32388/P7N5BO.2)) | Two field surveys. Study 1: iHEA Immunization Economics pre-conference 2019, all 41 posters billboard-style, 59 respondents (26 presenters). Study 2: CDC Laboratory Science Symposium 2020, 68 posters (33 billboard, presenters chose), 95 respondents (62 presenters, 33 attendees) | Billboard preferred for ease of understanding the main message (82% of attendees) and visual appearance (58%); **IMRaD preferred for details and rigour (67%)**. Presenters rated interaction higher with billboard posters (4.19 vs 3.71 of 5, t(60) = 2.06, p = .04): this is OSF teaching slide 19. No difference in preparation time (median 5 vs 6 h) or in productive discussion | Self-report; not randomised; preferences tested against a uniform one-third split; Morrison is a co-author; preprint. The authors' own conclusion is in the title: add methods and limitations |
| **Wolfe, Reineke & Lott**, "Comparative study of scientific research poster design favors complete assertion headings and no abstracts over other formats", *IEEE Trans Prof Commun*, 2025 ([doi](https://doi.org/10.1109/TPC.2025.3529094); [preprint](https://doi.org/10.31234/osf.io/n4qf3_v1)) | Study 1: 25 undergraduates, block-randomised within-subject, posters with full-sentence ("complete assertion") headings vs short topic headings, then a comprehension quiz. Studies 2a/2b: 22 people from an engineering-education conference's poster sessions and 15 mechanical-engineering faculty rated three formats: assertion headings, IMRD + abstract, #betterposter | Sentence headings raised comprehension (18.4 vs 17.2 of 20, p < .05) and 21 of 25 preferred them. Educators rated assertion headings and #betterposter equally easy to understand (3.8 and 3.8 of 5) and both easier than IMRD + abstract (3.1). Faculty preferred assertion headings over both; **#betterposter was the most polarising format** ("Absolutely love it!" against "I wish to never see a 'Better Poster' template for as long as I live") | Small samples; ratings rather than performance in Studies 2a/2b. Independent of Morrison |
| **Messina, Wells, Morrison, Hannan, Evans & Faulkes**, "From complexity to clarity: real-world performance of an accessible poster template", ISMPP EU 2024 poster ([figshare](https://doi.org/10.6084/m9.figshare.24948570.v2)) | Cochrane Colloquium 2023: three observers counted engagements (≥ 10 s viewing, talking, photos, QR scans) at 93 posters (40 on the organisers' accessible template, 41 traditional, 12 other); surveys onsite (n = 29, 13) and online (n = 284) | Trend to more engagement on template posters (p = 0.054); 13 of the 19 posters with < 1 engagement per 10 min were traditional; 46% of posters named most memorable used the template; > 90% online found template posters easier or comparable | Observational; poster position and topic not controlled; the authors list sample size, responder bias, familiarity and position as limits |
| **Wells, Faulkes, Hannan, Messina, Morrison, Petersen, Robertson & Strother**, "Are conference presentations accessible?", ISMPP EU 2023 poster ([figshare](https://doi.org/10.6084/m9.figshare.21892881.v5)) | Online survey, 493 respondents (57% with ≥ 1 accessibility need) | Rated ease of learning: #betterposter 4.0, two infographic posters 3.8 and 3.7, traditional 2.9 of 5. This is OSF teaching slide 24. They asked for less clutter (71%), bigger text (48%), plain language (42%). **For talks, they rated traditional slides mixing text and images (3.5) above TED-style talks with few, mostly-image slides, and above panels (2.8 and 3.0)**, used slide text to follow talks (42%) and wanted slides before or recordings after (≥ 60%) | Self-selected survey; ratings of example designs |
| **Faulkes**, "The 'wall of text' visual structure of academic conference posters", *Front Commun* 8, 2023 ([doi](https://doi.org/10.3389/fcomm.2023.1063345)) | Content analysis of award-winning posters from one large society over five meetings | About three-quarters use IMRD sections and two-thirds columns; few follow graphic-design best practice, so many are walls of text | Shows how common the problem is, even among winners; tests no alternative |
| **Bentsen & Østergaard**, "What makes a good poster? Evaluating #BetterPoster and classic formats at a scientific cancer conference", *J Cancer Educ* 41:49, 2026 ([doi](https://doi.org/10.1007/s13187-025-02622-1)) | 103 posters at one conference scored by raters who knew the format, including the authors, who had promoted it | First-impression score 32.5 vs 25.7 of 50 for #betterposter; over-simplified billboards scored poorly, and the authors conclude "both formats can be effective" | Unblinded ratings, not learning |
| **Khadka, Holt & Peeters**, *Explor Res Clin Soc Pharm* 13:100423, 2024 ([doi](https://doi.org/10.1016/j.rcsop.2024.100423), with [corrigendum](https://doi.org/10.1016/j.rcsop.2024.100436)); and, revising a poster-quality rubric, **Peeters, Kaun & Schmude**, *Pharmacy* 13:134, 2025 ([doi](https://doi.org/10.3390/pharmacy13050134)) | 378 pharmacy-education posters rated for visual impression and regressed on their features; the 2025 paper reports the same pattern in 642 | Wordiness lowered the rating most (β = −0.37); a modern (billboard-type) format (+0.28), logical sequence, more visuals and a QR code raised it; an abstract lowered it | Ratings by the authors, not learning |
| **Pfosser & Morrison**, "Eye tracking pilot: #betterposter design v2 enabled faster and easier understanding of results", *ScienceUX*, 2024 ([doi](https://doi.org/10.62329/wrtj2622)) | Lab eye tracker; 13 academics, 8 posters, 20 s each, randomised order | Cutting content pulled the gaze to the main parts; only the Generation 2 landscape layout got everyone to look at all the relevant parts, and the Generation 2 "presenter" layout best matched top-left-first reading. Recommends the presenter layout | A pilot, with the limits the authors list (n = 13, arbitrary stimuli and areas of interest, no baseline correction); Morrison is a co-author. The only published eye tracking of #betterposter; OSF slides 16–18 don't name their source |
| **Galibourg, Kumar & Grigoriadis**, "Visual attention and perceived attractiveness in scientific posters: an eye-tracking study", *Think Skills Creat* 61:102201, 2026 ([doi](https://doi.org/10.1016/j.tsc.2026.102201)) | 46 people viewed 15 posters varying text density, share of figures and margins | The light-text version was preferred most often (48%); image-rich layouts caught the eye sooner | Read as abstract; tests text density, not the billboard layout |
| **Young et al.**, *Curr Pharm Teach Learn* 11:204, 2019 ([doi](https://doi.org/10.1016/j.cptl.2018.11.011)) | 61 pharmacists compared an infographic poster with a text poster | Clarity rated the same; the infographic was more appealing but left out detail | Read as abstract |

**Taken together**: people like billboard posters and find the main message easier to get, and the
one randomised trial agrees on the main message but finds no gain in learning about the topic. The
positive results are mostly self-report or unblinded ratings, often by Morrison or by people who
had promoted the format. The repeated criticism is missing methods and rigour. Still untested:
Generation 2's "trigger emotion" and "surprise & delight", the ammo bar, and what attendees in a
real session take away from each format. Oronje et al. name naturalistic measurement as the main
open problem.

## 3. Do posters transfer knowledge at all?

Barely, which is the problem #betterposter set out to fix.

- **Goodhand et al. 2011**, *Clin Med* 11:138 ([doi](https://doi.org/10.7861/clinmedicine.11-2-138)). At a
  gastroenterology meeting of 1,800 delegates, fewer than 5% read any of seven posters watched; at two
  later meetings, fewer than 1.5% and 0.3%. Experts phoned two weeks later recalled a median 3.5 of 18
  points even of the prize-winning poster. Their favourite posters carried 326 words/m², the least
  favourite 782.
- **Salzl et al. 2008**, *Dtsch Arztebl Int* 105:78 ([doi](https://doi.org/10.3238/arztebl.2008.0078)).
  22% of 2,100 delegates joined the guided poster rounds; 55% said they wanted one-to-one discussion
  at the poster.
- **Saperstein et al. 2016**, *Acta Med Acad* 45:180 ([doi](https://doi.org/10.5644/ama2006-124.178)), a
  letter: 26 attendees retained 15% of four posters' take-home points after 3 days and 11% after 90.
- **Beamish et al. 2015**, *J Surg Educ* 72:278 ([doi](https://doi.org/10.1016/j.jsurg.2014.08.011)). At
  four conferences the presenter was at the poster for 21–86% of posters, and a quarter of posters
  were hard to read. Posters have to work without their presenter: the silent presenter.
- **Smith, Fuller & Dunstan 2004**, *J R Soc Med* 97:340 ([doi](https://doi.org/10.1177/014107680409700714)).
  Neurologists' 10–15-second scores of 31 posters correlated r = 0.75 with their detailed scores,
  about 0.65 for presentation and message but 0.02 for the science. First impressions count, and
  they judge presentation, not rigour.
- Reviews: **Ilic & Rowe 2013** (above), and **Peeters, Lee-Smith, Allen & Giuliano 2025**, *Innov
  Pharm* 16(3) ([doi](https://doi.org/10.24926/iip.v16i3.6629)), a systematic review of 439 articles,
  sorted by theme, with no pooled outcomes.
- And one for fun: a presenter whose blouse matched her poster drew more visitors per minute than
  when it clashed (**Keegan & Bannister 2003**, *CMAJ* 169:1291, [PMC280585](https://pmc.ncbi.nlm.nih.gov/articles/PMC280585/);
  one presenter, one session).

## 4. Titles, QR codes and type

**Titles that state the finding.** In 423 articles, short titles describing the result predicted
more citations and question titles fewer (**Paiva, Lima & Paiva 2012**, *Clinics* 67:509,
[doi](https://doi.org/10.6061/clinics/2012(05)17)); in 2,172 PLoS articles, finding titles and topic
titles were cited alike (**Jamali & Nikzad 2011**, *Scientometrics* 88:653,
[doi](https://doi.org/10.1007/s11192-011-0412-z)). Both are correlational. In randomised trials a
declarative title did not inflate readers' belief in the conclusion (**Wager, Altman, Simera & Toma
2016**, *Res Integr Peer Rev* 1:11, [doi](https://doi.org/10.1186/s41073-016-0018-3), n = 144), and
title wording did not change lay readers' comprehension (**Barać & Buljan 2023**, *ST-OPEN* 4,
[doi](https://doi.org/10.48188/so.4.8), n = 283). So a finding as the title doesn't mislead, and on
its own it changes little. Jargon is the clearer cost: papers with more of it in the title and abstract are
cited less (**Martínez & Mammola 2021**, *Proc R Soc B* 288:20202581,
[doi](https://doi.org/10.1098/rspb.2020.2581), 21,486 papers), and jargon disrupts reading even
when it is defined (**Shulman, Dixon, Bullock & Colón Amill 2020**, *J Lang Soc Psychol* 39:579,
[doi](https://doi.org/10.1177/0261927X20902177), N = 650).

**QR codes.** 41 of 79 attendees surveyed at one meeting (52%) scanned at least one poster's code;
most who didn't said they hadn't noticed them. Respondents said they would scan more if the code
said what it gave: the poster to review or share later, a video summary, or more than the poster
holds (**Messina et al. 2025**, "Half of Cochrane and ISMPP conference attendees scan poster QR
codes", ISMPP poster, [doi](https://doi.org/10.6084/m9.figshare.24948474.v3); Morrison co-author). A QR quiz with prizes across 2,680
posters drew 18% of 7,753 attendees (**Rissmiller et al. 2025**, *Acad Med* 100:1158,
[doi](https://doi.org/10.1097/ACM.0000000000006094)). Whether codes help anyone learn is untested;
make them visible and say what they give.

**Type size by distance.** Reading runs at full speed when the lowercase letters' height spans
about 0.2° to 2° of the reader's view (**Legge & Bigelow 2011**, *J Vis* 11(5):8,
[doi](https://doi.org/10.1167/11.5.8)). For a typeface with Arial's proportions (x-height about half
the point size) that gives:

| Size | Reads fluently up to about |
| --- | --- |
| 28 pt (the template's minimum) | 1.5 m |
| 48 pt | 2.5 m |
| 72 pt | 3.8 m |
| 125 pt (the main finding at 54 × 36 in) | 6.5 m |

So the 28 pt rule suits a reader who has stopped, and the main finding carries across an aisle. The US
sign standard for low-vision readers asks for more: capitals at least 16 mm tall under 1.8 m, plus
3.2 mm per 30 cm beyond ([ADA 2010 §703.5.5](https://www.access-board.gov/ada/#ada-703)).

**Typeface and alignment.** Serif or sans-serif makes no measurable difference to legibility
(**Arditi & Cho 2005**, *Vision Res* 45:2926, [doi](https://doi.org/10.1016/j.visres.2005.06.013);
**Richardson 2022**, *The Legibility of Serif and Sans Serif Typefaces*, Springer,
[doi](https://doi.org/10.1007/978-3-030-90984-0)). Justified text reads more slowly, especially in short
lines (**Gregory & Poulton 1970**, *Ergonomics* 13:427, [doi](https://doi.org/10.1080/00140137008931157);
**Trollip & Sales 1986**, *Hum Factors* 28:159, [doi](https://doi.org/10.1177/001872088602800204)), and
left-aligned text beat justified for finding information (**Ling & van Schaik 2007**, *Displays* 28:60,
[doi](https://doi.org/10.1016/j.displa.2007.04.003)). The only centred-versus-left test found is on
road signs: left was better for complex signs, centring fine for simple ones (**Zhang, Moys & Lickiss
2025**, *Visible Language* 59(2), [doi](https://doi.org/10.34314/y0wg1y79)). WCAG 2.2 (criterion 1.4.8)
asks for no justified text, at most 80 characters a line and line spacing of 1.5. So: left-align,
ragged right, short lines; centre only a line or two.

## 5. Slides

Almost all of this comes from classrooms, labs and recorded lectures with students, not from
conference talks with expert audiences. The principles probably transfer; how large the effects are
in a conference room is unknown.

**Sentence headlines with visual evidence (assertion–evidence).** Positive, modest, and mostly from
one group. Over four semesters of a geoscience course, students recalled 79% of the assertions
written as sentence headlines against 69% for phrase headlines (**Alley, Schreiber, Ramsdell & Muffo
2006**, *Tech Commun* 53:225; cohorts, not randomised). In the one randomised journal study, an
8-minute recorded talk with assertion–evidence slides gave better essay comprehension (d = 0.81) and
better scores a week later (d = 0.89), with no difference on immediate multiple choice (**Garner &
Alley 2013**, *Int J Eng Educ* 29:1564; n = 51 vs 59; six design changes at once). When the bullet
slides were given the same visuals, the advantage shrank to a non-significant trend (**Wolfe, Alley &
Garner 2012**, ASEE, [doi](https://doi.org/10.18260/1-2--21451)), so the visuals may do much of the
work. An independent study found lower workload (d = 0.32) but no gain in comprehension
(**Alzayed & Alzamel 2023**, *J Eng Res* 11:329, [doi](https://doi.org/10.36909/jer.16963)). A medical
lecture redesigned to multimedia principles raised retention (d = 1.49 immediately, 0.79 at four
weeks) and transfer (**Issa et al. 2013**, *Med Educ* 47:388, [doi](https://doi.org/10.1111/medu.12127);
successive cohorts). From real conference talks, the only data: in 105 continuing-education talks,
speakers who used more image-based slides got better ratings, while words per slide didn't matter
(**Ferguson, Phillips & Lin 2017**, *West J Emerg Med* 18:152,
[doi](https://doi.org/10.5811/westjem.2016.10.31484); ratings, not learning).

**The multimedia-learning principles behind the rules** (pooled effects; most from
[Noetel et al. 2022](https://doi.org/10.3102/00346543211052329), a review of 29 meta-analyses and 1,189
studies, whose mean effect is g = 0.38, larger when the presenter sets the pace, as in a talk):

| Principle | Effect | What it means for slides and posters |
| --- | --- | --- |
| Coherence: cut interesting but irrelevant material | g ≈ 0.33, and 0.43 when it stays on screen ([Sundararajan & Adesope 2020](https://doi.org/10.1007/s10648-020-09522-4); also [Rey 2012](https://doi.org/10.1016/j.edurev.2012.05.003)) | Signal-to-noise. No experiment isolates logos, footers or templates |
| Signalling: cue what matters | g ≈ 0.43 over 103 studies ([Schneider, Beege, Nebel & Rey 2018](https://doi.org/10.1016/j.edurev.2017.11.001)); d = 0.38 ([Alpizar, Adesope & Wong 2020](https://doi.org/10.1007/s11423-020-09748-7)); mainly for novices ([Richter, Scheiter & Eitel 2016](https://doi.org/10.1016/j.edurev.2015.12.003)) | Hierarchy, one accent colour, the headline as a cue |
| Spatial contiguity: words next to what they describe | g = 0.63 ([Schroeder & Cenkci 2018](https://doi.org/10.1007/s10648-018-9435-9)); d = 0.72 ([Ginns 2006](https://doi.org/10.1016/j.learninstruc.2006.10.001)) | Labels on the graph, not a legend or a separate text block |
| Modality: explain in speech, not on-screen text, beside a picture | d ≈ 0.72 ([Ginns 2005](https://doi.org/10.1016/j.learninstruc.2005.07.001)), but about 0.20 after correcting for publication bias | The explanation is yours to say |
| Verbal redundancy | Adding on-screen text to speech helped on average (g = 0.29), mostly for novices, presenter-paced material and material **without pictures**; key terms beat verbatim text ([Adesope & Nesbit 2012](https://doi.org/10.1037/a0026147)). Abridged text beat verbatim text and narration alone ([Yue, Bjork & Bjork 2013](https://doi.org/10.1037/a0031971)); full captions on a narrated animation hurt ([Mayer, Heiser & Lonn 2001](https://doi.org/10.1037/0022-0663.93.1.187)) | A sentence headline and labels, yes; paragraphs read aloud, no |
| Personalisation: conversational style | retention d = 0.30, transfer d = 0.54, fading in sessions over ~35 min ([Ginns, Martin & Marsh 2013](https://doi.org/10.1007/s10648-013-9228-0)) | Plain, direct language |
| Emotional design: pleasant colours, friendly faces | d ≈ 0.3–0.4 on retention, comprehension and transfer ([Brom, Stárková & D'Mello 2018](https://doi.org/10.1016/j.edurev.2018.09.004); replicated by [Wong & Adesope 2021](https://doi.org/10.1007/s10648-020-09545-x)) | Colour and imagery may help when they serve the content |
| Seeing the instructor | small retention gain, no transfer gain, and viewers look at the material less ([Beege et al. 2023](https://doi.org/10.1016/j.edurev.2023.100564); [Alemdag 2022](https://doi.org/10.1007/s10639-022-11154-w)) | Pointing and gaze help more than a face |

**Text on slides competes with your voice.** Regular slides reduced students' retention of what was
only spoken; concise slides avoided it (**Wecker 2012**, *Comput Educ* 59:260,
[doi](https://doi.org/10.1016/j.compedu.2012.01.013), N = 209). With PowerPoint, students retained 15%
less of the spoken-only information (**Savoy, Proctor & Salvendy 2009**, *Comput Educ* 52:858,
[doi](https://doi.org/10.1016/j.compedu.2008.12.005)). PowerPoint by itself does nothing for learning
(g = 0.07 over 48 studies; **Baker et al. 2018**, *Comput Educ* 126:376,
[doi](https://doi.org/10.1016/j.compedu.2018.08.003)). Bullet-by-bullet builds did worse than static
slides in one lab study (82% against 71%; **Mahar, Yaylacicegi & Janicki 2009**, *Inf Syst Educ J*
7(82)). Every one of 140 public slideshows broke basic perceptual and memory rules (**Kosslyn,
Kievit, Russell & Shephard 2012**, *Front Psychol* 3:230, [doi](https://doi.org/10.3389/fpsyg.2012.00230)).

**Background polarity.** Dark text on a light background is read better both in darkness and in
office light (**Buchner & Baumgartner 2007**, *Ergonomics* 50:1036,
[doi](https://doi.org/10.1080/00140130701306413)), the advantage is larger for small text (Piepenbrock,
Mayr & Buchner 2014, *Hum Factors* 56:942), and light text on dark was least legible in a dark room
(**Dobres, Chahine & Reimer 2017**, *Appl Ergon* 60:68, [doi](https://doi.org/10.1016/j.apergo.2016.11.001)).
None of these used projectors.

**Pointing, handouts, rehearsal.** An instructor's pointing gestures drew viewers' eyes to the slides
and improved learning from video lectures (**Pi, Hong & Yang 2017**, *Br J Educ Technol* 48:1020,
[doi](https://doi.org/10.1111/bjet.12471), n = 84), and turning toward the board helped more than an
always-visible face (**Stull, Fiorella & Mayer 2021**, *J Educ Psychol* 113:1441,
[doi](https://doi.org/10.1037/edu0000650)). **No study compares a hand with a laser pointer.**
Students given slide handouts took fewer notes and, in one of two studies, scored better (**Marsh &
Sink 2010**, *Appl Cogn Psychol* 24:691, [doi](https://doi.org/10.1002/acp.1579)); nobody has compared
a written handout with slide printouts. Rehearsing in front of an audience predicted the quality of
student speeches (**Menzel & Carrell 1994**, *Commun Educ* 43:17,
[doi](https://doi.org/10.1080/03634529409378958); correlational).

**Accessibility.** In the survey behind OSF slide 24, conference-goers, 57% of them with an
accessibility need, rated talks with slides mixing text and images above TED-style talks of mostly
images (3.5 against 2.8–3.0 of 5); 42% relied on reading slide text to follow talks, and most wanted
slides before or a recording after (Wells et al. 2023, §2). With the verbal-redundancy results above,
that argues for keeping the one-sentence message and the labels on every slide, not for stripping
slides to pictures.

## 6. Rule by rule

| Rule ([`principles.md`](../principles.md)) | Verdict | Main evidence |
| --- | --- | --- |
| §2.1 Message as a sentence | **Tested**, modest | Alley et al. 2006; Garner & Alley 2013; Wolfe et al. 2025; Lewis et al. 2025 (key message only) |
| §2.2 Plain language | **Supported** | Shulman et al. 2020; Martínez & Mammola 2021; Ginns, Martin & Marsh 2013; Oppenheimer 2006 |
| §2.3 Signal-to-noise | **Supported** in general; **untested** for logos, footers, templates | Sundararajan & Adesope 2020; Rey 2012; Mayer 2024 |
| §2.4 Effective redundancy | **Qualified**: short text plus speech helps, verbatim text read aloud hurts | Adesope & Nesbit 2012; Yue et al. 2013; Wecker 2012; Wells et al. 2023 |
| §2.5 Need to know first | **Tested** for the main message; costs detail | Lewis et al. 2025; Oronje et al. 2024 |
| §2.6 Hierarchy controls reading order | **Supported** (signalling); poster eye tracking is a pilot | Schneider et al. 2018; Alpizar et al. 2020; Pfosser & Morrison 2024 |
| §2.7 One family, left-aligned, one or two axes | **Qualified**: left-aligned and unjustified supported; serif choice irrelevant; one family and axes untested | Trollip & Sales 1986; Ling & van Schaik 2007; Arditi & Cho 2005 |
| §2.8 Colour carries meaning | **Supported** as signalling; mood colours modestly supported by emotional design | Alpizar et al. 2020; Brom et al. 2018 |
| §2.9 Figures: direct labels | **Supported** | Schroeder & Cenkci 2018; Ginns 2006 |
| §2.10 Conserve space | **Supported** for ratings and attention | Goodhand et al. 2011; Khadka et al. 2024; Galibourg et al. 2026 |
| §2.11 Images you own | Law, not evidence | |
| §3 Billboard centre, silent presenter, ammo bar | Centre **tested** (key message, preference); sidebars and ammo bar **untested**; methods under-served | §2 above |
| §3 Information foraging | **Theory** (web browsing) | Pirolli & Card 1995; Chi et al. 2001; Moody & Galletta 2015 |
| §3 Trigger emotion; surprise and delight | **Untested** on posters; irrelevant extras hurt, relevant pleasant design helps a little | Sundararajan & Adesope 2020; Brom et al. 2018 |
| §3 QR codes | About half of attendees scan; learning **untested** | Messina et al. 2025 |
| §3 Body text ≥ 28 pt | **Supported** for reading at about 1.5 m | Legge & Bigelow 2011 |
| §4 Light background | **Supported**, in any room | Buchner & Baumgartner 2007; Dobres et al. 2017 |
| §4 Hand, not laser | Pointing **supported**; hand versus laser **untested** | Pi et al. 2017; Stull et al. 2021 |
| §4 Handout, rehearsal, practising without slides | **Untested** or correlational | Marsh & Sink 2010; Menzel & Carrell 1994 |

## 7. Edison and the search by hand

Edison (PaperQA3, high effort) took about 33 minutes per question. Its answers are in
[`edison/posters/answer.md`](edison/posters/answer.md) and [`edison/slides/answer.md`](edison/slides/answer.md),
with summary tables (`artifact-00.md`) and the full trajectories (`trajectory.json`).

- **They agree** on every verdict that matters: one randomised poster trial, finding-first supported
  for the key message only, the multimedia principles strongly supported, information foraging
  untested on posters, logos, polarity on projectors and hand versus laser untested.
- **Edison added**: a 2026 case report from neurologic physical-therapy conferences (Ardolino,
  Nielsen & Morrison: 147 posters, billboards rated clearer, no difference in rigour or cognitive
  load), Rowe's 2019 finding that over 99% of posters leave nothing citable beyond an abstract,
  Mayer's 2024 median effect sizes, the 2023 review of 63 redundancy studies (Trypke, Stebner &
  Wirth, [doi](https://doi.org/10.3389/fpsyg.2023.1148035)), and a meta-analysis of PowerPoint, Prezi
  and oral talks (Moulton, Türkay & Kosslyn 2017, [doi](https://doi.org/10.1371/journal.pone.0178774)).
- **Edison missed**: Wolfe et al. 2025 (it called it "unobtainable"; the preprint is open), the
  surveys behind OSF slides 19 and 24, Messina et al.'s QR-code counts (it reported that no study had
  measured scan rates), the slide polarity experiments, and Wecker 2012.
- **Edison got wrong**: it attributes a claim about QR-code use in general to Arditi & Cho 2005, a
  paper on serifs. Its seductive-details effect (g = −0.43) comes from the 2018 thesis that preceded
  the published meta-analysis, whose overall effect is about 0.33. Check its citations before reusing
  them.
