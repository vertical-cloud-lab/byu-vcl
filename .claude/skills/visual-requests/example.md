# Example: the same machine step, asked for twice

A lab asked an agent for animations of the key steps of running an ultrasonic metal atomizer, then asked again
three hours later after the first result disappointed.

![The furnace-loading step from the first request (left: 2-D diagram with an operator figure) and the second (right: 3-D CAD render, cut away)](img/furnace_load_before_after.png)

**First request** (the visual part of a 368-word prompt that asked for about seven deliverables):

> similar to what you've done with GIFs and visualizations in [two earlier threads], I want you to divy up core steps and
> create similar visualizations for core or key steps ... For at least one, test out having a sort of human-style
> operator doing motions vs. just showing things moving on their own

What came back: 2-D diagrams drawn with matplotlib, and a stick-figure operator whose arm reached two to three
times its own length across the machine. The agent's own notes called the diagrams "in the spirit of the assembly
and machining clips" in the earlier work.

**Second request**:

> that animation previewed in the issue is hilariously bad. I don't think the users of the atomizer will have
> Elastigirl / Mr. Fantastic powers. I was picturing a nice, CAD-based render in 3D. What you showed looks
> terrible in comparison to the assembly GIF in [link], the static 3D cross section render in [link], and the
> assembly GIFs in [link]

What came back: a CAD model of the machine rendered in 3-D, step by step, with cutaways and no figure ("hands
are implied by the parts moving").

**What the second request did that the first didn't**

| Part | First | Second |
| --- | --- | --- |
| Medium | "similar visualizations": met literally by a 2-D diagram | "a nice, CAD-based render in 3D" |
| Reference | two whole pull requests | three specific images, each named by what it shows |
| Checks | none | one physical fact anyone can check: nobody's arm reaches across the machine |
| Bar | none | "looks terrible in comparison to" the named images |

What it left open came back as the next correction: when the cutaway should appear.

**Why the wording can't take all the credit.** The two runs also differed in model, in the files on hand
(the second started from a branch that held the first attempt), in scope (seven deliverables against four
fixes) and in having a failed draft to react to. This is one pair of requests, so treat it as an illustration
of the four parts, not as proof that the wording alone fixed the result.
