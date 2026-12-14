# Before an intro call with Ju Li's group: a one-page checklist

Work through this before Sterling introduces you. It takes a few evenings plus a weekend or two for the
demo. The background for every item is in [research-background.md](research-background.md).

### 1. Read (about four hours)

- [ ] Ju's call for visiting students, quoted in the [README](README.md#the-visiting-student-position-dec-14-2026), and the
      group's videos at <http://li.mit.edu/video>. Note which machines you see and which steps still look manual.
- [ ] The group's self-driving lab, CRESt: Zhang et al., "A multimodal robotic platform for multi-element
      electrocatalyst discovery," *Nature* 647, 390–396 (2025), <https://doi.org/10.1038/s41586-025-09640-5>.
      Skim the overview figure, the hardware, and how cameras and vision-language models catch faults.
- [ ] Two of the group's own metallurgy papers from the [reading list](research-background.md#start-here).
      For each, note the matrix metal, the particle, how the particles got in, and what was tested.
- [ ] One outside paper on particles in printed metals: Martin et al., *Nature* 549, 365 (2017),
      <https://doi.org/10.1038/nature23894> (nanoparticles that let "unprintable" aluminum alloys print), or
      Smith et al., *Nature* 617, 513 (2023), <https://doi.org/10.1038/s41586-023-05893-0> (GRX-810, an
      oxide-dispersion-strengthened alloy made by laser powder bed fusion).
- [ ] The lab's own pieces you could build on: the [vertical lab page](https://vertical-cloud-lab.github.io/byu-vcl/),
      the [powder doser](https://github.com/vertical-cloud-lab/powder-doser), the
      [in-chamber doser concept](../../../modules/miniature-powder-doser/miniature-doser/README.md#where-it-was-first-drawn-inside-the-atomizer-chamber)
      and the [corrosion runbook](../../../potentiostat/ezstat-pro/README.md#7-corrosion-checks-for-the-alloy-work).

### 2. Know the words

Be able to explain each in one sentence: dispersion vs. precipitation strengthening; Orowan bypass; Zener
pinning; wetting and agglomeration; in-situ vs. ex-situ particles; creep and why fine particles slow it;
displacement damage (dpa) and helium bubbles; open-circuit potential and polarization resistance (LPR).

### 3. Build one small demo (a weekend or two)

Pick one. Each uses hardware the lab already has; ask before you touch a lab machine.

- [ ] **A. Agent-tuned powder dosing.** Give an agent a small command-line tool for the lab's powder doser
      (or a printed auger, a stepper and a load cell) and let it tune auger speed and tapping to hit
      100–500 mg within ±2 %. Use two safe powders, one free-flowing (table salt) and one fine and cohesive
      (baking soda). Plot error against trial number. *Why it matters:* weighing out ceramic additions is
      the first step of every composite, and fine ceramic powders are exactly the ones that clog.
- [ ] **B. Camera plus vision-model watchdog.** Point a camera at a running machine (the printer in the
      arm cell, the doser's outlet) and have an agent flag failures (a clog, a failed print, a missed pick)
      with a timestamped log and a still of each. *Why:* CRESt watches its runs this way, and laser and arc
      deposition need the same eyes on the melt pool.
- [ ] **C. Agent-run electrochemistry.** With the CubXL team, run the runbook's OCP → LPR → hold sequence on
      a dummy cell, then on a metal coupon in 3.5 % NaCl, and have the agent fit polarization resistance and
      write the summary. *Why:* corrosion testing is the "testing" half of Ju's loop.

Write it up in a short README: a photo or a 60 s video, one plot, what the agent did and what you did, and
one mistake (yours or the agent's) you caught.

### 4. A two-minute pitch

Who you are; the demo (one link); which step of their make-and-test loop you would own; and what you would
hand over after 10–12 weeks. [Research background, section 5](research-background.md#5-pitches-a-student-could-make)
has worked examples.

### 5. Questions for his postdocs

1. Which route are you automating first: stir casting, arc melting, powder metallurgy (milling plus
   sintering or hot pressing), or laser or arc additive manufacturing?
2. How do the particles get in: added as powder (and how do you fight agglomeration and poor wetting), or
   formed in the melt by a reaction?
3. Where is the bottleneck today: dosing and mixing, melting and casting, cutting and polishing, testing, or
   imaging?
4. What measurement closes the loop, and how fast is it? Hardness or nanoindentation as a stand-in for creep,
   small-punch tests, electrochemical corrosion, ion irradiation?
5. What do agents do in the lab now: plan experiments, write instrument code, run machines, read images?
   Which tools?
6. What would a visiting student own, and what does "done" look like after a summer?
7. What safety training comes before hands-on work with molten metal, lasers, arcs and fine powders, and how
   long does it take?
8. Logistics: start date and length, housing, stipend, any export-control limits on the nuclear work, and
   whether designs can be published or open-sourced.

**Afterwards:** send a thank-you within a day, with the one-paragraph project idea you discussed.
