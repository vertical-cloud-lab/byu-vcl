# Higgsfield GPU with Unreal Engine, Blender and Claude

A research note for [issue #439](https://github.com/vertical-cloud-lab/byu-vcl/issues/439). It covers
Higgsfield's GPU rental product, what their Unreal Engine city post actually did, what that would
cost us, the terms that matter for a lab, and where it could fit VCL. The pages were read on
2026-11-30, rendered in headless Chrome because they are client-side apps that a plain fetch sees
as an empty shell. Higgsfield was running a "75% off" promotion that day, so the prices move.

## Summary

- **What it is.** Higgsfield GPU, which they also call "GPU Harness", rents a cloud computer with an
  NVIDIA GPU (L40S up to B300) and creative apps installed on it (Unreal Engine, Blender, Houdini,
  Nuke, DaVinci). You watch its desktop in a browser tab. The selling point is that Claude drives the
  machine through Higgsfield's MCP connector or CLI: type `/gpu` in Claude, approve a price, and the
  agent rents the card, runs Blender or Unreal on it and brings the frames back.
- **What the blog shows.** Claude agents (Fable 5.2) built a beach town in Blender entirely in
  Python: 11 modules, 2,538 assets, 60,386 placements, 126 M triangles. Unreal Engine 5.8.4
  rendered it with hardware ray-traced Lumen, using 11 rented RTX PRO 6000 and L40S machines over
  three days. The film is 40 s long.
- **Cost.** It is billed in credits: 71/h for an L40S and 98/h for an RTX PRO 6000. Depending on the
  plan, that comes to about **$0.95–5.00/h for an L40S** and **$1.31–6.89/h for an RTX PRO 6000**.
  The low end needs a promotional, prepaid annual plan whose monthly credits don't roll over. RunPod
  lists the same cards at about $0.8–1.1/h and $1.7–2.7/h. **BYU's Office of Research
  Computing has 16 L40S GPUs that are free to BYU researchers.**
- **Fit for VCL.** It's plausible for occasional outreach and documentation renders of lab hardware,
  such as exploded views and lab fly-throughs. It's poor for anything quantitative (synthetic
  training data, colour work, robot simulation), and poor for unpublished designs, because by
  default the terms let Higgsfield train on uploaded content.
- **Recommendation.** Don't build infrastructure on it. If we want to try it, run one small, capped
  pilot (below) and run the same job on ORC's L40S nodes for comparison. The workflow ideas are
  worth keeping whatever we rent.

## What Higgsfield GPU is

From [higgsfield.ai/gpu](https://higgsfield.ai/gpu) and [/gpu/all](https://higgsfield.ai/gpu/all):

| GPU | Memory | Credits/min | Credits/h |
| --- | --- | --- | --- |
| L40S | 48 GB | 1.183 | 71 |
| RTX PRO 6000 | 96 GB | 1.633 | 98 |
| H100 | 80 GB | 2 | 120 |
| H200 | 141 GB | 2.233 | 134 |
| B200 | 180 GB | 2.933 | 176 |
| B300 | 288 GB | 3.283 | 197 |
| Rubin | 288 GB | contact sales | |

- **Billing.** You pay by the second from the moment the computer is ready, with no minimum. A
  computer stops by itself after 10 minutes with nothing running. If a card is busy you aren't
  charged.
- **Apps.** The page lists Nuke, Houdini, DaVinci, VectorCraft, Unreal Engine, PhotoCraft, Blender and
  FilmCraft. There are one-click Blender presets, including `/exploded-view` ("show how an object fits
  together"), and you can import LoRAs from Hugging Face. When you pick Unreal Engine, an agent
  installs it, which takes about 15–20 minutes.
- **Access.**
  - **Web UI:** *Launch a computer*, then *Cloud computer*, *Unreal Engine*, *card/CPU/memory*,
    *Start rental* and *Open the desktop*. The desktop appears in a browser tab.
  - **Claude:** type `/gpu` after connecting the [Higgsfield MCP](https://higgsfield.ai/mcp).
  - **Claude Code:** `npm i -g @higgsfield/cli`, then `higgsfield auth login` (which signs in through a
    browser), then `npx skills add higgsfield-ai/skills`.
- **Storage is ephemeral.** The blog says: "A rented computer stops on schedule, and whatever is still
  on it goes with it."
- **Not stated** on any page read: the operating system, the CPU, RAM and disk sizes, regions, or
  whether you can install arbitrary software. The blog does install Blender next to Unreal, which
  suggests you can.

## What the city post actually did

[How We Rendered a 3D-Modeled City in Unreal Engine on Higgsfield GPU](https://higgsfield.ai/@higgsfield.studio/blogs/how-we-rendered-a-3d-modeled-city-in-unreal-engine-on-higgsfield-gpu)
(Nov 20, by @higgsfield.studio, which is Higgsfield's own account, so it is marketing):

1. **Rent one card.** Don't add more until the final render, because a rented card bills even while
   it waits.
2. **Write a rules file, then block out the town.** The rules fix the conventions: metres, x east,
   y north, z up; one deterministic Python `build()` function per module; repeated objects placed as
   instances; one material name per surface type, used everywhere; three levels of detail (eye
   level, 15 m, 300 m); invented brands only. The blockout is grey shapes at real size.
3. **One agent per module** (ground, plants, streets, shops, marina, wheel, signs and so on). Each
   agent renders grey previews of its own module and reports triangles and weak spots. The modules
   went through five rounds.
4. **Move it to Unreal.** Each asset goes over as its own FBX, with a layout file of positions,
   rotations and scales. An editor Python script places the instances, with Nanite for solid meshes.
   Blender's materials are not exported: Unreal maps each material *name* to a CC0 Poly Haven 4K
   material. They checked the transfer with a 1 m cube (it should be 100 units) and the same camera
   in both apps.
5. **Render** with Movie Render Queue and hardware Lumen, at 1920×1080 and 30 fps. Each frame is 64
   samples rendered at 3840×2160, with a 180° shutter, no texture streaming and manual exposure.
6. **Grey-to-render transitions.** They rendered Blender solid-view frames from the same cameras,
   on a laptop, and blended them into the Unreal frames with a wipe that moves by depth.

The numbers they report:

- **Hardware:** 11 rented computers over three days: 7 RTX PRO 6000 and 4 L40S. The final film used
  8 of them. The post gives **no total credit figure** for the city.
- **Drone shot:** 390 frames on three RTX PRO 6000s took 395.6, 766.4 and 868.9 s, which is
  2.9–6.1 s per frame. That's 0.56 GPU-hours, or **about 55 credits**.
- **Sunset shot:** 180 frames took 1,000–1,019 s on one RTX PRO 6000 (about 27 credits). An L40S took
  8.2–8.6 s per frame.
- **First Unreal editor start on a fresh machine: 15 to 113 minutes**, mostly compiling shaders. On an
  RTX PRO 6000 that is **25–185 credits per machine before the first frame**, which is more than the
  drone shot's whole render. A restart takes about a minute.
- **Problems:** in one round, 4 of 7 final renders had darker rectangles that "don't flicker". Since
  then they trust a render only if a second run gives the same frames. An L40S also renders slightly
  darker than an RTX PRO 6000, so all the frames in one shot should come from one card model.

Two takeaways. The **frames themselves are cheap**. The money goes into keeping a GPU machine
rented while the agent models (work that needs no GPU: they drew the grey shots on a laptop), and
into shader compiles that every fresh machine repeats. The vendor's smaller example confirms the
scale: a 62-frame Blender Cycles walk cycle on one L40S took 14 min of rental and 16.79 credits
([post](https://higgsfield.ai/@higgsfield.studio/blogs/how-to-model-in-blender-with-claude-and-render-on-higgsfield-gpu)).
Their 75 s liquid film took 5,653 credits on 14 RTX PRO 6000s.

## Cost in dollars

The prices come from [higgsfield.ai/pricing](https://higgsfield.ai/pricing) on 2026-11-30. All of
these plans are billed yearly. The page didn't show top-up prices.

| Plan | $/month | Credits/month | $/credit | L40S $/h | RTX PRO 6000 $/h | H100 $/h |
| --- | --- | --- | --- | --- | --- | --- |
| Ultra, promo price | 40 | 3,000 | 0.0133 | 0.95 | 1.31 | 1.60 |
| Plus, promo price | 30 | 1,200 | 0.0250 | 1.77 | 2.45 | 3.00 |
| Ultra, list price | 129 | 3,000 | 0.0430 | 3.05 | 4.21 | 5.16 |
| Plus, list price | 59 | 1,200 | 0.0492 | 3.49 | 4.82 | 5.90 |
| Starter | 19 | 270 | 0.0704 | 4.99 | 6.89 | 8.44 |

- **Prepaid and use-it-or-lose-it.** Subscription credits expire at the end of each month (§9.4), and
  add-on credits after 90 days (§9.6). Rendering comes in bursts, three days of it in the blog's
  case, so the real cost per credit used is higher than in the table unless every month's allocation
  gets spent.
- **For comparison:** RunPod lists the L40S at about $0.79–1.09/h and the RTX PRO 6000 at about
  $1.69–2.69/h. Those listings are undated, so check them live. **BYU ORC's `marylou13l` partition has
  4 nodes with 4× L40S 48 GB each, "made available for free to researchers"**
  ([resources](https://rc.byu.edu/documentation/resources),
  [letter of support, Feb 2026](https://rc.byu.edu/proposals)).
- Higgsfield itself rents its training compute from GPU clouds (an
  [NVIDIA case study](https://www.nvidia.com/en-us/case-studies/higgsfield/) describes Nebius). So the
  GPU Harness is presumably a resale layer, and the markup pays for the agent integration and the
  pre-installed desktop. That last point is my inference: Higgsfield doesn't say so.

## Terms that matter for a lab

From the [Terms of Use](https://higgsfield.ai/terms-of-use-agreement) as of 2026-11-30:

- **§4.4: they can train on what we upload.** "Your Content, Inputs, and Outputs may be used by
  Company to train, develop, enhance, evolve, and improve its … AI models". This does not apply under
  an Enterprise Agreement. Files we put on a rented machine count as Content, so **nothing unpublished
  (pre-paper or pre-patent designs) should go there** without enterprise terms. Hardware that is
  already public on GitHub is a smaller concern.
- **§5.2(iv): limits on training our own models.** We may not use "the Service, any Outputs, or any
  data derived therefrom" to train ML models. The exception is models we train *using the Service*
  on our own Inputs. On a plain reading that could cover synthetic training images rendered on their
  GPUs, so get a written answer before using it for datasets.
- **§11.12: whatever an agent does through MCP counts as ours,** including the credits it spends.
- **§9.3 refunds:** only within 7 days, and only if no credits have been used.
- **§3.2 storage:** they have no obligation to store our content. **§2.1:** users must be 18 or over.
  **§18:** binding arbitration, with a 30-day opt-out.

**Vendor track record.** The Register
[reported in February 2026](https://www.theregister.com/2026/02/06/higgsfield_ai_job_loss/) on
backlash over a post boasting about replacing creative jobs. Its sources also accused the company
of predatory billing (refusing refunds once the service has been used, "unlimited" plans that
turned out to be limited trials) and deceptive marketing. Higgsfield didn't respond to The
Register. Billing complaints are common on review sites as well. If we sign up: one lab account,
prepaid credits only, no automatic top-up, and read the checkout carefully, since the pricing page
defaults to annual billing.

**Unreal Engine licensing.** For academic, non-commercial linear content it is likely free, but
Epic revised the EULA on 2026-10-30, adding a seat-subscription clarification and audit rights
([change log](https://www.unrealengine.com/eula-change-log/unreal)). Read the
[current EULA](https://www.unrealengine.com/eula) before any sponsored or commercial use. On a
rented Higgsfield machine it is also unclear whose Epic licence the install runs under.

## Where it could fit VCL

| Use | Fit | Notes |
| --- | --- | --- |
| Exploded-view or assembly animations of our hardware (digital pipette, Findus P200, CubXL gantry, OT-2 lid mount) for docs, talks and YouTube | **Good** | Onshape export (STEP, glTF), then Blender driven by Python, then a Cycles render. Small jobs, under 20 credits each going by the vendor's own example. Blender alone is enough; Unreal is overkill. Note that the Onshape API is currently returning 402, so exports go through the browser for now (see CLAUDE.md). |
| A CB154 fly-through or "cloud lab" visualisation for onboarding, safety plans and proposals | **Plausible** | The same pattern as the city at room scale: floor plan (`cb154.pdf`) plus equipment placements, a rules file, FBX plus a layout file, then Unreal. It's a one-off and mostly agent time, so build it on a CPU and rent only for the final frames. |
| Synthetic images to train vision models (deck, plate or well detection for the lid camera) | **Poor here** | §5.2(iv) is ambiguous on this. Lumen isn't spectral, so it's no help with sensor colour calibration. BlenderProc or Isaac Sim Replicator on ORC's L40S nodes is the better route. |
| Robot or gantry simulation (robot arms, CubXL) | **Poor** | Unreal isn't the usual tool. Isaac Sim, MuJoCo or Gazebo are, and Higgsfield doesn't list them. |
| Agent-driven rendering from our `@claude` CI sessions | **Not yet** | This would need a Higgsfield credential in `claude.yml`, and the documented CLI login is a browser sign-in. If we ever want it, copy the `@claude-print` pattern: a separate workflow, an environment secret and an approval gate, because `/gpu` asks a human to approve the price. |

## Ideas worth keeping, whatever we rent

- **Write a rules file first** (units, axes, origin, material names, levels of detail), so parallel
  agents, or students, can't disagree about which way is north.
- **Make each module a deterministic Python `build()`**, and place repeated objects as instances
  rather than copies.
- **Move geometry and layout, not materials:** FBX plus a JSON layout, with materials re-bound by
  name to CC0 libraries (Poly Haven). Check the transfer with a 1 m cube and with the same camera in
  both apps.
- **Model on a CPU and rent a GPU only for final frames.** Previews, grey shots and agent iteration
  don't need RT cores.
- **Render twice and compare** before trusting a batch. Keep each shot on one GPU model. **Copy frames
  off ephemeral machines as soon as each part finishes.**

## A capped pilot, if we try it

1. Pick one public lab part that we can already export, and have Claude script a 5–10 s exploded
   view in Blender (Higgsfield has a `/exploded-view` preset for exactly this).
2. Render it once on one Higgsfield L40S, and once on ORC `marylou13l` (Blender Cycles with OptiX,
   headless). An ORC account request is free.
3. Compare the total cost, the wall-clock time and the setup friction. The budget is the Starter
   plan's monthly credits (270, which is about 3.8 L40S-hours) or less, and the pilot needs no
   unpublished files.

If the pilot calls for Unreal specifically (Lumen look, large scenes), test Unreal's Linux headless
Movie Render Queue on ORC before paying for repeated shader compiles on throwaway machines.

## Sources

- Higgsfield: [city post](https://higgsfield.ai/@higgsfield.studio/blogs/how-we-rendered-a-3d-modeled-city-in-unreal-engine-on-higgsfield-gpu),
  [Blender walk-cycle post](https://higgsfield.ai/@higgsfield.studio/blogs/how-to-model-in-blender-with-claude-and-render-on-higgsfield-gpu),
  [GPU page](https://higgsfield.ai/gpu), [GPU catalog](https://higgsfield.ai/gpu/all),
  [pricing](https://higgsfield.ai/pricing), [MCP / CLI](https://higgsfield.ai/mcp?tab=claude-code),
  [Terms of Use](https://higgsfield.ai/terms-of-use-agreement). All read 2026-11-30.
- BYU ORC: [resources](https://rc.byu.edu/documentation/resources), [proposals / letter of support](https://rc.byu.edu/proposals).
- RunPod pricing: [runpod.io/pricing](https://www.runpod.io/pricing).
- [The Register, 2026-02-06](https://www.theregister.com/2026/02/06/higgsfield_ai_job_loss/).
- Epic: [Unreal EULA](https://www.unrealengine.com/eula), [EULA change log](https://www.unrealengine.com/eula-change-log/unreal).
