/* A made-up session, so the engine can be tried without any data. Copy this file to start a scene.
   In a real clip every quote, tick and time comes from the thread (see SKILL.md). */
(function () {
  const S = E.stage({ where: "<b>example-repo</b> · issue 12 · invented for this demo", chips: [{ type: "CHECK" }] });
  const q = E.human(S, {
    who: "A person", role: "asks", avatar: "P", color: "#4F7A5A", when: "9:00 AM",
    text: "@claude the balance drifted overnight. Which log shows when it started?", t0: 1, cps: 30, appear: 0.4, hero: { s: 1.15 },
  });
  const T = q.__submit, s0 = T + 1.6;
  const steps = ["Read last night's balance log", "Compare it with the room temperature", "Write up what matches"]
    .map((text, i) => ({ text, a: s0 + i * 1.4, c: s0 + i * 1.4 + 1.2 }));
  const done = s0 + 4.4;
  const a = E.agent(S, {
    kind: "claude", when: "9:01 AM", t0: T + 1, doneAt: done, finished: "Claude finished in <b>6m 10s</b>", steps,
    answer: `<p><b id="key">The drift starts at 2:14 AM</b>, four minutes after the air handling switched off.</p>`, streamAt: done + 0.4, wps: 10,
  });
  E.hl(S, a.__answer.querySelector("#key"), done + 2.4);
  E.camera(S, [{ t: T + 1, dur: 1.2, el: a, at: "top" }]);
  const end = done + 5;
  S.duration = end + 3;
  E.timeline(S, {
    tz: "UTC",
    map: [[0, "2026-01-05T09:00:00Z"], [T, "2026-01-05T09:00:20Z"], [T + 1, "2026-01-05T09:01:00Z"], [done, "2026-01-05T09:07:10Z"], [S.duration, "2026-01-05T09:07:20Z"]],
    marks: [{ t: T, label: "Asked" }, { t: done, label: "Answered" }],
  });
  E.endcard(S, { type: "CHECK", claim: "The log had the answer", src: "example-repo, issue 12", t0: end });
  window.SCENE = S;
})();
