# Running long design rounds in CI jobs

Only needed when the agent runs as a job on a hosted machine (GitHub Actions or similar) that is wiped at the end.
The numbers are from one lab's 4-core, 16 GB runners with no GPU.

- **The machine and its disk go away.** Commit or upload each finished render, video or table as soon as it is
  done. Renders left in an ignored folder had to be rendered again from scratch.
- **Overload kills the job.** Eight parallel render, audit and encode jobs got two runners shut down. A
  whole-facility scene peaked at 6.7 to 7.7 GB; at most three heavy jobs at once, each waiting for free
  memory, kept runners alive.
- **Fit the round to the job's time limit.** Plan the round as a numbered list, push after each finished piece,
  and end with what is done and what isn't, so the next job can pick up the rest.
- **Credentials can expire mid-job.** If the job's token lives an hour, push and report before then or refresh it.
- **Keep long renders in the foreground.** A render started in the background dies when the session ends.
- **CPU rendering sets the frame rate.** A whole-facility 1080p frame took 0.6 to 0.8 s on software OpenGL. Motion
  drawn at 6 to 15 fps and encoded at 30 fps was what fit; say so rather than claim 30 fps motion.
- **Comment-triggered agents.** A note without the trigger word starts nothing, and two triggers on one thread at
  once can start two runs whose branches clash.
