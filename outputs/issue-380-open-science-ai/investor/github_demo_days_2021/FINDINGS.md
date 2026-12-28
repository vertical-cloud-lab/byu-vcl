# What GitHub's 2021 "Why open source?" stream says, and how it holds up

Sterling asked for <https://www.youtube.com/watch?v=3WKcYYatWO4> to be downloaded through one of the lab's Pis,
processed, and reported on. It is GitHub's *Why open source? Why would a company want to open source? Why would you?
#DemoDays*, a live stream posted on 2021-04-16 and 1 h 14 min long. AJ, a GitHub product manager, opens it. Andrea Griffiths of
GitHub then interviews Eddie Jaoude, an open-source consultant who runs the EddieHub community, and they take
questions from viewers. [`README.md`](README.md) says how it was fetched (through the atomizer-room Pi, which only
relayed the traffic) and processed. This file says what it found, and checks the video's claims against the
evidence that this PR collected for the investor view.

![What the conversation touched on, and when](figures/themes.png)

## In one paragraph

The video makes a good case for why developers and engineering teams gain from working in the open: better habits,
faster fixes and easier hiring. It makes a thin case for how open work gets paid for, and one of its reassurances
was already wrong the week it aired. Its arguments rest on people paying attention to a project: reading its
documentation, raising issues, reviewing changes and building reputations. That is the link this PR finds AI is
cutting. Read it as a well-meant picture of open source just before AI, from two parties with a stake in openness,
not as evidence of what openness earns.

## The main points, in plain terms

1. **The case it makes is mostly about people, not money.**
   Community and collaboration come up in 41 of the conversation's 72 minutes, money in 18, and hiring and security in
   13 each. Much of the money talk is about salaries, hiring costs and sponsorship rather than how a company earns
   from open code. AI is never mentioned, and science and research not in substance (the two hits are "a university
   student" and "your research").

   **What it means:** it is a good account of why people like working in the open, and a weak guide to whether the
   work can pay for itself.

2. **The reasons it gives companies are better code, easier hiring and less overhead, and each rests on one story.**
   Eddie says code gets better once staff know their peers will see it (22:05). One UK government department hired
   "a team of like 20 people in a few weeks. This usually takes months" from its contributors (25:04). A one-line
   documentation fix took "three people days" and about four weeks through a support ticket, where a pull request
   would have taken minutes (39:07). No figure in the video goes beyond these stories.

   **What it means:** these are plausible, and a viewer agreed with the hiring point on screen. But they come from one
   consultant's clients. Treat them as things to try and measure in your own setting, not as findings.

3. **Its advice on making money is the usual route, which this PR's data back, but the big outcomes are rarer than it implies.**
   Open most of the code and keep "the crown jewels" closed (46:23). Sell a hosted version and support (64:34). Some
   open-source companies "have been sold for millions or billions" (45:41). In this PR's data, 59.5% of the stars
   that companies hold on GitHub's 2,000 most-starred projects sit with companies that sell the project in another
   form, so this is indeed the common model. But only 37 of the 339 companies that sell one of those projects (about
   one in nine) ever had a disclosed value of $1 billion or more ([part 2](../owners/FINDINGS.md)).

   **What it means:** the model is sound, and it is the one most open-source companies use. The billion-dollar sale is
   the exception.

4. **"No one is gonna steal your company idea" was contradicted that week.**
   A viewer asked how a company can make money while open-sourcing everything (44:14, on screen). The first answer
   was that no one will steal your idea (44:50). On 2021-04-12, four days before the video was posted, Amazon had
   [announced OpenSearch](https://aws.amazon.com/blogs/opensource/introducing-opensearch/), "a community-driven, open
   source fork of Elasticsearch and Kibana". It came three months after Elastic
   [changed its license](https://www.elastic.co/blog/licensing-change) (2021-01-14), because "some cloud service
   providers have taken open source products and provided them as a service without investing back into the
   community". Andrea mentioned Elastic in passing (32:48), and no one brought up the dispute.

   **What it means:** the risk is not that someone copies your idea. It is that a bigger company sells your released
   work as a service. In this PR's data, three of the four best-known license changes led others to carry on the
   last open version without the company ([memo, concern 7](../INVESTOR_MEMO.md#7-what-happens-if-the-licence-has-to-change-later)).
   Choose the license with that in mind from the start.

5. **Sponsorship, its "direct way to make money", seldom pays a living. Being visible does more for a career.**
   Eddie calls GitHub Sponsors "the direct way to make money" (59:58). Part 2 collected 532 owners of GitHub's
   most-starred and science-topic projects that have a Sponsors page. The median one has 2 public, active sponsors.
   The median community project that collects
   money on Open Collective takes in about $2,100 a year ([part 2](../owners/FINDINGS.md)). Eddie's own income comes
   the other way: "I don't go hunting for my clients ... that's all because of my open source work" (60:20). Eddie
   also tells of a 19-year-old maintainer hired for two weeks at "four times what I was getting paid" (66:46).

   **What it means:** for a person, open work pays mostly as a public portfolio that brings paid work. For a project,
   donations rarely pay a maintainer.

6. **It predates AI coding tools, and its whole case rests on what AI is now changing.**
   GitHub [announced Copilot](https://github.blog/news-insights/product-news/introducing-github-copilot-ai-pair-programmer/)
   ten weeks later (2021-06-29), and ChatGPT came out about 19 months later. The benefits the video describes all run
   through people's attention:
   - newcomers reading the documentation and spotting a missing step (15:48);
   - the community closing duplicate issues before the maintainer gets there (25:49);
   - contributions as a public CV (63:13);
   - employers finding staff among contributors.

   This PR's evidence is that AI is cutting exactly that channel
   ([memo, concern 8](../INVESTOR_MEMO.md#8-how-does-ai-change-who-captures-the-value-of-open-work)):
   - new Stack Overflow questions are down 99% since late 2022;
   - Tailwind's documentation visits fell 40% and its revenue nearly 80% while its use hit a record;
   - maintainers such as curl's had to handle floods of low-quality AI-written reports.

   The same evidence has gains too. Copilot raised contributions to open source in two studies, and AI companies
   bought open-source teams (Bun, Astral).

   **What it means:** the parts of the video that still hold best are the ones tied to running, hosting or supporting
   software. The parts about being found through your docs and your pull requests need re-checking now.

7. **On data, it draws the same line this PR found companies draw.**
   Eddie says clients wrongly fear that opening their code exposes their data: "they think their data is part of
   their code base and it's not" (21:59). This PR found that no AI-for-science company opens the data its business
   runs on, though several publish the data behind their papers ([part 4](../closed_vs_open_data/FINDINGS.md)).

   **What it means:** opening code and opening data are separate decisions, and treating them separately is normal.

8. **Its security claims are opinions, apart from one checkable point about cost.**
   Eddie argues that private code is less safe because people commit passwords and keys to it (40:29), and that more
   eyes catch more problems (57:00). Neither is measured in the video, and this PR didn't test security. The checkable
   point: security tools that are free for public projects. A large company took months to approve $30 a month for
   one on a private project, because it "couldn't sign off things that were less than 500" (55:37).

   **What it means:** work in the open from the first day, so that no secret ever enters the history (48:30), is
   sound practice. "Open is more secure" is a belief, not a result.

9. **The people making the case have a stake in it, and say so.**
   GitHub hosts the open work the stream encourages, and Eddie sells advice on open-sourcing. "Not to plug GitHub
   too much" (50:18) comes in the middle of a plug for GitHub Actions and its Marketplace. Andrea predicts that "the
   future of businesses is very correlated with their open source adoption. That is 100% what's gonna happen"
   (53:42). This PR found no such link for investors:
   - companies that began as open source did worse on the stock market than closed ones, though possibly by chance
     (H1);
   - popularity on GitHub barely predicts a company's value (H8).

   The video has had 3,517 views in five years and eight months, and its 15 comments are mostly thanks and greetings.

   **What it means:** this is the kind of source the memo's
   [concern 9](../INVESTOR_MEMO.md#9-is-the-evidence-used-to-sell-openness-reliable) warns about. It is useful for
   why people choose openness, not for what openness returns.

## What it means for you

- **If you run a lab or a project that shares its work, like DAL.** The video's practical advice still stands:
  - work in the open from the start, so no secret ever enters the history;
  - open documentation and tools first;
  - use a clear license;
  - use the free tools that public projects get.

  Its case for money doesn't carry over to a lab. The memo's plan stands: grants first, a DOI for the data behind each
  paper, and a written rule for holding back bulk data.
- **If you're thinking of starting a company from open work.** The video's route (a hosted service, support, a closed
  core) is the common one, and this PR's data back it. Its reassurance that no one will take your work is wrong.
  Plan the license and the trademark for the day a larger company offers your work as a service.
- **If you invest.** Treat the video as advocacy by parties with a stake, with stories in place of numbers. It
  explains why engineers want to work in the open. It doesn't help price a company.
- **If you fund science.** The video assumes maintainers give their time: small projects run on "individual
  generosity" (Andrea, 32:01), and having time to contribute "is definitely a privilege" (63:56). That gap is where a
  funder can help. In this PR's data the organizations that keep shared projects going run on a few million dollars a
  year, and community projects on a few thousand.

## The claims, checked

Times are in the video. "This PR" means this round's data and memo, linked above. Every quote appears in both
transcripts, Whisper's and YouTube's own.

| # | The video's claim | What it rests on | What this PR's evidence and dated sources say | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Opening code improves it, because staff take more care when peers can see their work (22:05) | Eddie's clients, no numbers | Not tested here | Not tested |
| 2 | Hire from your contributors: about 20 people in a few weeks instead of months (25:04) | One UK government department | Not tested here. A viewer agreed on screen (27:53) | One story |
| 3 | Companies already run on open source without paying: "Have you paid for one license? No" (29:00) | General observation | Firms would need $8.8 trillion to replace the open source they use (Hoffmann, Nagle and Zhou 2024, [memo, concern 1](../INVESTOR_MEMO.md#1-will-the-company-keep-enough-of-the-value-it-creates)) | Fits |
| 4 | A closed process costs more: a one-line documentation fix took three person-days and about four weeks (39:07) | One client, Eddie's own count | Not tested here | One story |
| 5 | Private code is less safe, because people commit keys and passwords to it (40:29); more eyes find more problems (57:00) | Opinion, one story | Not tested here | Not tested |
| 6 | Security tools are free for open projects; a big company took months to approve $30 a month (55:37) | One story | Not tested here; checkable against vendors' terms | Plausible |
| 7 | "No one is gonna steal your company idea" (44:50) | Advice heard at an event | AWS announced its OpenSearch fork on 2021-04-12, four days before the video was posted, after Elastic's 2021-01-14 license change aimed at cloud providers. Three of the four best-known license changes led to such forks (memo, concern 7) | **Contradicted** |
| 8 | Some open-source companies "have been sold for millions or billions" (45:41) | No names given | 37 of 339 companies selling a top-2,000 project (10.9%) ever reached a disclosed $1B. 38 were acquired, 8 at a known price ([part 2](../owners/FINDINGS.md), H9) | True, but rare |
| 9 | Open most of the code, keep the crown jewels closed (46:23); sell a hosted version and support (64:34) | Netflix as the example | 59.5% of company-held stars on the 2,000 most-starred repos sit with companies that sell the project in another form (H7, 95% CI 50–68%) | Fits |
| 10 | GitHub Sponsors is "the direct way to make money" (59:58) | Eddie's own income | Median owner with a Sponsors page: 2 public sponsors. Median Open Collective budget: about $2,100 a year (part 2) | Not for most people |
| 11 | Open work brings paid work: clients come to Eddie through it (60:20); a student maintainer earned four times a contractor's rate (66:46) | Eddie's own career, one story | Not tested here. Fits the memo's point that someone has to sell something alongside the open work | Plausible |
| 12 | "The future of businesses is very correlated with their open source adoption" (Andrea, 53:42) | Opinion | Companies that began as open source did worse after listing (H1, possibly chance). Stars barely predict a company's value (H8, ρ = 0.18) | Not supported |
| 13 | Opening code doesn't expose your data (21:59) | Advice | AI-for-science companies open papers' data, never the data the business runs on (H16, [part 4](../closed_vs_open_data/FINDINGS.md)) | Fits |
| 14 | Open source "levels the playing field. There's no kind of barrier to entry" (33:00) | Opinion | Starting is free, but keeping going isn't: shared projects run on thin budgets (H11), and the video itself spends four minutes on burnout | Partly |
| 15 | Being found through your work: newcomers fix the docs, the community triages, contributions are a CV (15:48, 25:49, 63:13) | Eddie's experience | The channel AI is cutting: Stack Overflow questions −99% since late 2022, Tailwind's docs visits −40% (memo, concern 8, [evidence](../evidence/ai_and_funding_evidence.md#a-ai-and-the-open-source-business-funnel)) | Dated by AI |

## The viewers' questions, and the answers

Viewers' comments and questions came up on screen as banners, read by OCR and checked by eye
([`data/banners.csv`](data/banners.csv)). Nine were comments, mostly greetings and agreement, and five were
questions. Viewers' names are left out here.

| On screen | Question | The answer, in short |
| --- | --- | --- |
| 30:24 | "How are they already consuming open source?" | Not taken up directly. The talk moved on to companies' dependencies, Git and Kubernetes |
| 44:14 | "What can you say to company owners to persuade them to take the route of OSS and still be able to make money of it? Even when OpenSourcing everything?" | No one will steal your idea. Some open-source companies sold for billions. Open 90% and keep the crown jewels closed. Start with documentation |
| 48:14 | "When to consider a closed sourced project 'ready for open sourcing' (within a company)" | "The day the project is thought about or kind of conceived": it is more efficient, and no secret ever enters the history |
| 54:04 | "Do you think security could be compromised with open source projects?" | No: GitHub's tools, more eyes, and third-party services that are free for open projects |
| 59:25 | "can open source be monetized?" | Yes: GitHub Sponsors directly, and indirectly the clients, jobs, support contracts and hosted versions that visible work brings |

## The video in brief

| Time | Chapter (the uploader's) | Minutes | What is said |
| --- | --- | --- | --- |
| 0:00 | Welcome and introductions | 3.7 | Countdown, then AJ opens a new season with a discussion in place of the usual product demos |
| 3:40 | Open source origins | 5.2 | Eddie's first contributions, typo fixes before GitHub |
| 8:52 | The role of a professional | 4.8 | What an open-source professional is; helping companies see that opening code doesn't open their data |
| 13:38 | Community and collaboration | 7.0 | "Collaboration first, code second"; newcomers find missing steps; inclusive language |
| 20:41 | Open source for business | 10.6 | Quality goes up, hiring from contributors, companies already consume open source, licenses |
| 31:16 | Sustainable project growth | 6.5 | Small projects run on generosity and sponsors; templates; burnout; htop, carried on by a community fork |
| 37:46 | Selling open source to bosses | 4.7 | Quantify a real example (the docs fix); start with documentation |
| 42:28 | Audience Q&A | 16.2 | Burnout ("little and often"), money, readiness, security, a GitHub Actions plug |
| 58:40 | Closing thoughts | 15.3 | Monetization, interviewing for collaboration, the student maintainer, translators as contributors, events |

[`data/chapters.csv`](data/chapters.csv) adds the words spoken and the minutes with money talk in each chapter.
Money comes up mainly in *Open source for business* (8 of its 11 minutes), then after the viewer's money question.
[`figures/contact_sheet.jpg`](figures/contact_sheet.jpg) shows six stills. Apart from the countdown, the host's
camera and the end card, the picture is two webcams throughout, with no slides or screen shares.

## How sure we are

- **The transcript is sound.** Whisper and YouTube's own automatic captions differ on 8.7% of words, mostly fillers
  that Whisper leaves out ([`data/transcript_check.json`](data/transcript_check.json)). Every quote here appears in
  both.
- **The theme counts are rough.** They count minutes in which any word from a short list is spoken. "Money" includes
  salaries and hiring costs, and "community" is a word Eddie uses often. They show what the conversation dwelt on,
  not how well each topic was argued.
- **The checks compare unlike things.** This PR measured the companies behind GitHub's most popular projects, their
  stars, valuations and budgets. The video speaks of typical companies and individuals. A "fits" or "contradicted"
  means the PR's evidence points the same way or the other way, not that it settles the claim.
- **Three outside facts were read on their own pages:** AWS's OpenSearch announcement, Elastic's license change and
  GitHub's Copilot announcement, with their publication dates. Nothing else outside this PR was checked. Eddie's
  stories about clients can't be checked.
- **It is one video.** It was made in April 2021, has had 3,517 views, and speaks for two people, not for GitHub or
  the field. Roles are as stated in the video. AJ's introduction gives the host's and Andrea's roles at GitHub.

## Files

| File | What it is |
| --- | --- |
| [`README.md`](README.md) | How the video was fetched through the Pi and processed, and how to reproduce it |
| [`data/metadata.json`](data/metadata.json) | Title, date, length, chapters, description, counts and the 15 comments (text only) |
| [`data/banners.csv`](data/banners.csv) | The 14 on-screen viewer comments and questions, with times |
| [`data/themes_by_minute.csv`](data/themes_by_minute.csv), [`data/themes_summary.csv`](data/themes_summary.csv) | Theme word counts per minute, and the totals behind the figure |
| [`data/chapters.csv`](data/chapters.csv) | The uploader's chapters, words spoken, minutes with money talk |
| [`data/transcript_check.json`](data/transcript_check.json) | Whisper against YouTube's captions |
| [`data/fetch_log.json`](data/fetch_log.json), [`data/pi_health.csv`](data/pi_health.csv) | Every download (time, size, sha256), the tools, and the Pi's health before and after |
| [`figures/themes.png`](figures/themes.png), [`figures/contact_sheet.jpg`](figures/contact_sheet.jpg) | The figure above, and six stills |
| [`scripts/`](scripts/) | `fetch_via_pi.sh`, `transcribe.py`, `json3_to_segments.py`, `frames.py`, `analyze.py`, `figures.py`, `trim_metadata.py`, `print_transcript.py` |
