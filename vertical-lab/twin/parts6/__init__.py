"""Discovery to qualification for one part: a function network per anchor part, run on the twin's round 6 engine.

byu-vcl issue 579 (thread 5 of DAL issue 568). Six anchor parts (``network.PARTS``), each with a FLAIME-style
function network (``network.build``): composition, then powder (dose, press, atomize, sieve), then print (FT-1's
process window), then heat treatment, then properties (tensile, fatigue, cryo, thermal), then the part-level tests and
qualification gates. Every step is booked on round 6's facility (``twin.round6.Facility6``): its stations, routes,
build-out and facility window (ready between day 60 and day 100, drawn per seed). See ``README.md`` in this folder.
Everything here is simulated.
"""
