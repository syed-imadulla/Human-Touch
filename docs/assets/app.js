/* Human Touch site — vanilla JS, no dependencies, no network calls. */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* Safe element builder: text only, never parses HTML from data. */
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function code(text) { return el("code", null, text); }

  /* ---------------- DATA ---------------- */
  var PHASES = [
    { act: "read", cmd: "scan", icon: "🔎", title: "Count every tell first",
      tag: "A baseline, so you can see exactly what improved.",
      does: ["Runs scripts/scan.py on .txt, .md or .docx when code can run", "Counts em dashes, tell words, stock phrases, chatbot leftovers, markdown", "Checks sentence rhythm and repeated openers", "Falls back to the 10-point checklist when code can't run"],
      asks: ["Paste or attach text"], writes: ["Tells: 14 (baseline)"], time: "10 s" },
    { act: "read", cmd: "genre", icon: "🧭", title: "Know what it is and who reads it",
      tag: "A methods section, an email and a script shouldn't sound alike.",
      does: ["Research paper, thesis, abstract, assignment, email, post, docs or script", "Loads the matching guide: academic, citations, genres, translated drafts", "Notes the venue: journal, university or platform"],
      asks: ["Which journal or university?", "Who reads it?"], writes: ["genre + venue"], time: "5 s" },
    { act: "read", cmd: "point", icon: "📍", title: "Find the actual point",
      tag: "What do you claim, and on what evidence?",
      does: ["Pulls out each claim and the evidence behind it", "Never adds evidence you didn't give", "Marks claims that have no support yet"],
      asks: ["Data or numbers to include?"], writes: ["claim map"], time: "10 s" },
    { act: "shape", cmd: "structure", icon: "🏗️", title: "Every section does its job",
      tag: "IMRaD moves for papers, the ask up front for emails.",
      does: ["Introduction: territory → gap → what this paper does", "Results report; Discussion interprets", "Openings start with the real question, endings with the implication"],
      asks: [], writes: ["reordered sections"], time: "20 s" },
    { act: "shape", cmd: "calibrate", icon: "⚖️", title: "Match each claim to its evidence",
      tag: "State results. Hedge inferences once. Flag speculation.",
      does: ["Uses the hedging ladder: state · suggest · may also · one possible explanation", "Removes stacked hedges like 'may potentially'", "Removes unsupported boosters like 'clearly proves'", "Adds your stance where the text is vague"],
      asks: ["What do you conclude?"], writes: ["calibrated claims"], time: "20 s", key: true },
    { act: "shape", cmd: "specify", icon: "🎯", title: "Numbers, not hype",
      tag: "'Plays a crucial role' becomes the effect size.",
      does: ["Swaps vague importance for your number, mechanism or citation", "Leaves a [placeholder] when the detail is missing", "Never invents a fact, figure or reference"],
      asks: ["Effect size? Sample? Source?"], writes: ["[placeholders] to fill"], time: "20 s" },
    { act: "polish", cmd: "cut", icon: "✂️", title: "Remove the fingerprints",
      tag: "The full pattern list, every time.",
      does: ["Zero em dashes in papers; consistent quotes; no chat Unicode", "40+ tell words swapped: delve, underscore, pivotal, realm…", "Stock phrases, 'not only… but also', triads, '…, highlighting', 'serves as'", "Keeps significant, robust, leverage when they're technical"],
      asks: [], writes: ["clean wording"], time: "20 s", key: true },
    { act: "polish", cmd: "rhythm", icon: "🎵", title: "Read it aloud",
      tag: "Varied, natural cadence without forced fragments.",
      does: ["Mixes short and long sentences where meaning invites it", "Breaks repeated openers and identical paragraph shapes", "Re-checks modal verbs (may / will / must) and negations"],
      asks: [], writes: ["final wording"], time: "10 s" },
    { act: "polish", cmd: "rescan", icon: "🔁", title: "Prove it's clean",
      tag: "Scan again and report before → after.",
      does: ["Runs the scanner on the revised text", "Fixes anything left, except correct technical terms", "Reports 'Tells: 14 → 0' in the change list"],
      asks: [], writes: ["Tells: 14 → 0"], time: "10 s" },
    { act: "polish", cmd: "integrity", icon: "📋", title: "Flags and disclosure",
      tag: "Honest about what it changed and what you must check.",
      does: ["Lists unverifiable claims and suspicious citations", "Checks APA, IEEE, Vancouver, Harvard or Chicago consistency (flags only)", "Writes an AI-use disclosure for your journal or university, and where it goes"],
      asks: ["Venue for disclosure?"], writes: ["flags", "disclosure"], time: "15 s" }
  ];
  var ACTS = { read: "🔎 Read it", shape: "⚖️ Shape it", polish: "✂️ Polish it" };

  /* Tell Ring: [icon, tell, action G=CUT IE=REWRITE NG=KEEP, fix] */
  var JURORS = [
    ["—", "The em dash", "G", "Comma, colon, parentheses, or a new sentence."],
    ["🔍", "\"delves into\"", "IE", "Rewritten as \"examines\"."],
    ["📌", "\"plays a pivotal role\"", "IE", "Rewritten with the real effect: \"raised yield by 12%\"."],
    ["🌍", "\"In today's fast-paced world\"", "G", "Cut. Start with the actual subject."],
    ["➰", "\"…, highlighting the importance of\"", "G", "Cut, or made into its own sentence with evidence."],
    ["🤷", "\"may potentially\"", "IE", "One hedge: \"may\"."],
    ["👥", "\"Experts agree\"", "IE", "Named source and citation, or cut."],
    ["3️⃣", "Rule of three", "IE", "\"fast, scalable, and robust\" → the one that's true."],
    ["🔬", "\"robust\" (standard errors)", "NG", "Kept: it's a technical term here."],
    ["🤖", "\"I hope this helps!\"", "G", "Chatbot leftover. Deleted."],
    ["✨", "\"**Key finding:**\"", "G", "Markdown bold removed; plain sentence."],
    ["📊", "\"statistically significant\"", "NG", "Kept: statistical meaning."]
  ];
  var RATINGS = [["Clarity", 9], ["Specificity", 9], ["Claim calibration", 8], ["Your voice", 8],
    ["Genre fit", 9], ["Rhythm", 8], ["Integrity (nothing invented)", 10], ["Disclosure ready", 10]];

  var RULES = [
    ["Never invent", "No facts, numbers, citations, quotes or stories that you didn't supply. Gaps become [placeholders]."],
    ["Keep the meaning", "Your claims and certainty stay yours. May stays may; will stays will."],
    ["Keep technical terms", "Significant, robust, leverage, power, bias: never swapped for 'friendlier' words."],
    ["Zero em dashes", "In research papers, unless the journal's house style uses them."],
    ["Specific beats decorative", "A number, a mechanism or a citation instead of 'crucial role'."],
    ["Calibrated, not timid", "State results, hedge inferences once, flag speculation. No 'clearly proves'."],
    ["Say what you think", "Your stance and your limitations, stated plainly."],
    ["Useful signposting stays", "'However' and 'Section 3 shows' do real work. 'Moreover' chains don't."],
    ["Clarity over variety", "Short, direct sentences are fine, especially for non-native writers."],
    ["Flag, don't fix, citations", "It checks style and consistency. It never rewrites references from memory."],
    ["Disclose honestly", "Academic edits end with a ready-to-paste AI-use statement."],
    ["No disguise tricks", "No fake typos, slang or random breaks to 'look human'. Good writing, not camouflage."]
  ];
  var TIMELINE = [
    ["0:00", "Abstract", "/human-touch Tighten this abstract for an Elsevier journal."],
    ["0:05", "Introduction", "Gap stated precisely. 'Significant gap' becomes the exact missing study."],
    ["0:15", "Methods", "One step per sentence. Tells cut, terms kept."],
    ["0:25", "Results", "Numbers in, interpretation moved to the Discussion."],
    ["0:35", "Discussion", "Your stance, honest limitations, calibrated implications.", true],
    ["0:50", "References", "Flags mismatches and missing DOIs. You verify each one."],
    ["0:55", "Re-scan", "Tells: 31 → 0 across the paper."],
    ["1:00", "Disclosure", "Statement pasted in the right place. Ready to submit.", true]
  ];
  var TREE = [
    ["d", "skills/human-touch/"], ["f", "├── SKILL.md", "workflow, rules, output", true],
    ["d", "├── references/"], ["f", "│   ├── patterns.md", "the full AI-tell list", true], ["f", "│   ├── academic-writing.md", "IMRaD, hedging, stance"],
    ["f", "│   ├── citations.md", "APA · IEEE · Vancouver"], ["f", "│   ├── translated-drafts.md", "multilingual fixes"],
    ["f", "│   ├── disclosure.md", "publisher + university rules", true], ["f", "│   └── …", "genres, examples, sources"],
    ["d", "└── scripts/"], ["f", "    └── scan.py", "exact tell scanner", true]
  ];
  var PROMPT = "You are my writing editor. Edit the text I paste next so it is clear, specific, well-calibrated and in my own voice, without changing its meaning.\n\nRules: Never invent facts, numbers, citations, quotes or personal stories; put [placeholders] where details are missing. Keep my claims and certainty level (may stays may). Keep technical terms exactly (significant, robust, leverage, power, bias). Use zero em dashes in research papers. Replace inflated words (delve, underscore, showcase, pivotal, crucial, intricate, multifaceted, meticulous, comprehensive, leverage, utilize, facilitate, enhance, foster, realm, landscape, tapestry, insights, garner, myriad, plethora, moreover, furthermore, additionally) with plain ones. Cut stock phrases (\"in today's fast-paced world\", \"it is important to note that\", \"plays a pivotal role\", \"a testament to\", \"shed light on\", \"paving the way\", \"a growing body of literature\", \"underscores the need\"). Avoid \"not only… but also\", rule-of-three lists, trailing \"…, highlighting the importance of\" clauses, \"serves as\" (use \"is\"), stacked hedges (\"may potentially\"), vague attribution (\"experts agree\" without a citation), chatbot phrases, bold labels and markdown. Match each claim to its evidence: state results plainly, hedge inferences once, flag speculation. State the author's stance and limitations. Vary sentence length naturally; no deliberate errors.\n\nReturn: (1) the revised text, (2) 3–6 bullets on what changed, (3) flags for me: unsupported claims, citations to check, placeholders, possible meaning shifts, (4) for academic work, a short AI-use disclosure statement and where it usually goes.\n\nReply \"Ready, paste your text\" and wait.";
  /* ---------------- UTIL ---------------- */
  var toastEl = $("#toast"), toastT;
  function toast(msg) {
    toastEl.textContent = msg; toastEl.classList.add("show");
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove("show"); }, 1800);
  }
  function copyText(text, btn) {
    function ok() { toast("Copied ✓"); if (btn) { btn.classList.add("done"); btn.textContent = "copied"; setTimeout(function () { btn.classList.remove("done"); btn.textContent = "copy"; }, 1600); } }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(ok, function () { fallback(); });
    } else fallback();
    function fallback() {
      var ta = el("textarea"); ta.value = text; ta.setAttribute("readonly", ""); ta.className = "sr-copy";
      ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); ok(); } catch (e) { toast("Press Ctrl+C to copy"); }
      document.body.removeChild(ta);
    }
  }
  $$("[data-copy],[data-copy-from]").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = b.getAttribute("data-copy");
      if (!t) { var src = document.getElementById(b.getAttribute("data-copy-from")); t = src ? src.textContent : ""; }
      copyText(t, b);
    });
  });
  $("#promptText").textContent = PROMPT;

  /* nav shadow + progress + active link */
  var nav = $("#nav"), prog = $("#progress"), links = $$(".nav nav a");
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
    nav.classList.toggle("scrolled", y > 10);
    prog.style.width = (h > 0 ? (y / h) * 100 : 0) + "%";
    var cur = null;
    links.forEach(function (a) { var s = document.querySelector(a.getAttribute("href")); if (s && s.getBoundingClientRect().top < 140) cur = a; });
    links.forEach(function (a) { a.classList.toggle("active", a === cur); });
  }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* typed terminal line */
  var typedEl = $("#typed"), cmds = ["/human-touch Tighten this abstract", "/human-touch Review my LinkedIn post", "/human-touch Fix this email to my HOD", "/human-touch Check my IEEE references", "/human-touch Clean up my translated draft"];
  if (reduce) typedEl.textContent = "/human-touch";
  else (function typeLoop(i, j, del) {
    var w = cmds[i];
    typedEl.textContent = w.slice(0, j);
    if (!del && j < w.length) return setTimeout(typeLoop, 70, i, j + 1, false);
    if (!del) return setTimeout(typeLoop, 1300, i, j, true);
    if (j > 0) return setTimeout(typeLoop, 30, i, j - 1, true);
    setTimeout(typeLoop, 250, (i + 1) % cmds.length, 0, false);
  })(0, 0, false);

  /* hero parallax tilt */
  var stage = $("#heroStage"), tilt = $("#heroTilt");
  if (!reduce && stage) {
    stage.addEventListener("pointermove", function (e) {
      var r = stage.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      tilt.style.transform = "rotateX(" + (-y * 26) + "deg) rotateY(" + (x * 26) + "deg)";
    });
    stage.addEventListener("pointerleave", function () { tilt.style.transform = ""; });
  }
  /* card tilt */
  if (!reduce) $$(".tiltable").forEach(function (c) {
    c.addEventListener("pointermove", function (e) {
      var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      c.style.transform = "perspective(700px) rotateX(" + (-y * 10) + "deg) rotateY(" + (x * 10) + "deg) translateY(-4px)";
    });
    c.addEventListener("pointerleave", function () { c.style.transform = ""; });
  });

  /* ---------------- FLOW ---------------- */
  var actsEl = $("#acts"), panel = $("#panel"), rail = $("#rail"), stations = [], current = 0, playTimer = null;
  var STARTER = ["start", "pick", "ideate", "plan", "pitch"];
  var FOLDS = { pick: ["decode"], ideate: ["users", "compete"], plan: ["validate", "stress", "lock"] };
  var starterOn = false;
  function idx(cmd) { for (var k = 0; k < PHASES.length; k++) if (PHASES[k].cmd === cmd) return k; return -1; }
  function stepFrom(i, dir) {
    if (!starterOn) return i + dir;
    var pos = STARTER.indexOf(PHASES[(i + PHASES.length) % PHASES.length].cmd);
    if (pos < 0) pos = dir > 0 ? -1 : STARTER.length;
    var next = (pos + dir + STARTER.length) % STARTER.length;
    return idx(STARTER[next]);
  }
  Object.keys(ACTS).forEach(function (k) {
    var box = el("div", "act"); box.setAttribute("data-act", k);
    box.appendChild(el("h3", null, ACTS[k]));
    var row = el("div", "stations");
    row.style.setProperty("--n", PHASES.filter(function (p) { return p.act === k; }).length);
    PHASES.forEach(function (p, i) {
      if (p.act !== k) return;
      var b = el("button", "station"); b.type = "button";
      b.setAttribute("aria-label", "Pass " + (i + 1) + ": " + p.cmd);
      b.appendChild(el("span", "num", String(i + 1).padStart(2, "0") + " · pass"));
      b.appendChild(el("span", "cmd", p.cmd));
      b.appendChild(el("span", "ic", p.icon));
      b.addEventListener("click", function () { stop(); show(i, true); });
      stations[i] = b; row.appendChild(b);
    });
    box.appendChild(row); actsEl.appendChild(box);
  });

  function show(i, userInitiated) {
    current = (i + PHASES.length) % PHASES.length;
    var p = PHASES[current];
    var spos = STARTER.indexOf(p.cmd);
    stations.forEach(function (s, k) {
      s.classList.toggle("on", k === current);
      s.classList.toggle("done", starterOn ? (STARTER.indexOf(PHASES[k].cmd) > -1 && STARTER.indexOf(PHASES[k].cmd) < spos) : k < current);
    });
    rail.style.width = (starterOn && spos > -1 ? (spos + 1) / STARTER.length : (current + 1) / PHASES.length) * 100 + "%";
    panel.textContent = "";
    var main = el("div", "panel-main");
    var mainPhases = PHASES.filter(function (x) { return x.cmd !== "retro"; }).length;
    var phaseLabel = "Pass " + (current + 1) + " of " + mainPhases;
    if (starterOn && spos > -1) phaseLabel = "Starter step " + (spos + 1) + " of " + STARTER.length;
    var ph = el("div", "phase", phaseLabel + " · " + ACTS[p.act].replace(/^\S+\s/, "") + " · ~" + p.time);
    main.appendChild(ph);
    var h = el("h3"); h.appendChild(document.createTextNode(p.icon + " " + p.title + " "));
    main.appendChild(h);
    var cmdLine = el("p", "cmd-line mt0"); cmdLine.appendChild(code("pass: " + p.cmd));
    if (p.key) cmdLine.appendChild(el("span", "badge trial", "★ KEY PASS"));
    main.appendChild(cmdLine);
    main.appendChild(el("p", "tag", p.tag));
    if (starterOn && FOLDS[p.cmd]) {
      var fold = el("p", "fold-line");
      fold.appendChild(el("b", null, "Starter path also covers: "));
      fold.appendChild(document.createTextNode(FOLDS[p.cmd].map(function (c) { return "/hack:" + c; }).join(", ") + " (short versions)"));
      main.appendChild(fold);
    }
    var ul = el("ul"); p.does.forEach(function (d) { ul.appendChild(el("li", null, d)); }); main.appendChild(ul);
    var aside = el("aside");
    var a1 = el("div", "kv"); a1.appendChild(el("b", null, "It may ask")); (p.asks.length ? p.asks : ["Nothing, runs on its own"]).forEach(function (q) { a1.appendChild(el("span", "chip q", q)); });
    var a2 = el("div", "kv"); a2.appendChild(el("b", null, "It produces")); p.writes.forEach(function (w) { a2.appendChild(el("span", "chip w", w)); });
    var a3 = el("div", "kv"); a3.appendChild(el("b", null, "Then"));
    if (starterOn && spos > -1) {
      a3.appendChild(spos < STARTER.length - 1 ? code("→ /hack:" + STARTER[spos + 1]) : el("span", null, "Build, then /hack:ship for the PDF (optional)."));
    } else {
      a3.appendChild(current < PHASES.length - 1 ? code("→ " + PHASES[current + 1].cmd) : el("span", null, "You get: revised text · what changed · flags · disclosure."));
    }
    aside.appendChild(a1); aside.appendChild(a2); aside.appendChild(a3);
    panel.appendChild(main); panel.appendChild(aside);
    if (!reduce) { panel.classList.remove("flip"); void panel.offsetWidth; panel.classList.add("flip"); }
    if (userInitiated && window.innerWidth <= 860) {
      var d = document.querySelector(".flow-detail");
      if (d) d.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "nearest" });
    }
  }
  var playBtn = $("#playFlow");
  function stop() { clearInterval(playTimer); playTimer = null; playBtn.textContent = "▶ Play the edit"; playBtn.setAttribute("aria-pressed", "false"); }
  function play() {
    if (playTimer) return stop();
    var lastIdx = starterOn ? idx(STARTER[STARTER.length - 1]) : PHASES.length - 1;
    if (current >= lastIdx) show(starterOn ? idx(STARTER[0]) : 0);
    playBtn.textContent = "❚❚ Pause"; playBtn.setAttribute("aria-pressed", "true");
    playTimer = setInterval(function () { if (current >= lastIdx) return stop(); show(stepFrom(current, 1)); }, 2600);
  }
  playBtn.addEventListener("click", play);
  $("#prevPhase").addEventListener("click", function () { stop(); show(stepFrom(current, -1), true); });
  $("#nextPhase").addEventListener("click", function () { stop(); show(stepFrom(current, 1), true); });
  var starterBtn = $("#starterPath"), starterNote = $("#starterNote");
  if (starterBtn) {
    starterBtn.addEventListener("click", function () {
      stop();
      starterOn = !starterOn;
      starterBtn.setAttribute("aria-pressed", starterOn ? "true" : "false");
      starterBtn.textContent = starterOn ? "Show all 14 phases" : "🌱 Starter path";
      if (starterNote) starterNote.hidden = !starterOn;
      actsEl.classList.toggle("starter", starterOn);
      stations.forEach(function (s, k) { s.classList.toggle("dim", starterOn && STARTER.indexOf(PHASES[k].cmd) < 0); });
      show(starterOn ? idx(STARTER[0]) : current);
    });
  }
  var backBtn = $("#panelBackLink");
  if (backBtn) {
    backBtn.addEventListener("click", function () {
      var a = $("#acts");
      if (a) a.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    });
  }
  document.addEventListener("keydown", function (e) {
    var t = e.target.tagName; if (t === "INPUT" || t === "TEXTAREA") return;
    var f = $("#flow").getBoundingClientRect();
    if (f.top > window.innerHeight || f.bottom < 0) return;
    if (e.key === "ArrowRight") { stop(); show(stepFrom(current, 1), true); }
    if (e.key === "ArrowLeft") { stop(); show(stepFrom(current, -1), true); }
  });
  show(0);

  /* ---------------- COURT ---------------- */
  var running = false;
  var ring = $("#ring"), ringStage = $("#ringStage"), ringHint = $("#ringHint"), jurorEls = [];
  /* Ring physics: auto-spin, drag with momentum, hold to fan out, tap to flip. */
  var RS = { angle: 0, vel: 0, auto: reduce ? 0 : -0.16, tilt: -10, tiltT: -10, scale: 1, scaleT: 1,
    spread: 0, spreadT: 0, baseR: 260, dragging: false, held: false, paused: false, visible: true };
  function placeJurors() {
    var r = RS.baseR + RS.spread;
    jurorEls.forEach(function (j, i) { j.style.transform = "rotateY(" + (i * 30) + "deg) translateZ(" + r.toFixed(1) + "px)"; });
  }
  function layoutRing() {
    var w = ring.offsetWidth || 130;
    RS.baseR = Math.round((w / 2) / Math.tan(Math.PI / 12) + 22);
    placeJurors();
  }
  JURORS.forEach(function (d, i) {
    var j = el("div", "juror"), inner = el("div", "inner");
    var f = el("div", "jcard front");
    f.appendChild(el("span", "no", "TELL " + (i + 1)));
    f.appendChild(el("span", "av", d[0]));
    f.appendChild(el("span", "nm", d[1]));
    var b = el("div", "jcard back " + (d[2] === "NG" ? "ng" : d[2] === "G" ? "g" : "ie"));
    b.appendChild(el("span", "stamp", d[2] === "NG" ? "KEPT" : d[2] === "G" ? "CUT" : "REWRITTEN"));
    b.appendChild(el("span", "why", d[3]));
    inner.appendChild(f); inner.appendChild(b); j.appendChild(inner);
    ring.appendChild(j); jurorEls.push(j);
  });
  layoutRing(); window.addEventListener("resize", layoutRing);

  var lastSpread = -1, rafOn = false;
  function frame() {
    if (!RS.visible) { rafOn = false; return; }
    if (!RS.dragging) {
      if (RS.paused || RS.held) RS.vel *= 0.86;
      else RS.vel += (RS.auto - RS.vel) * 0.025;
      RS.angle += RS.vel;
    }
    RS.tilt += (RS.tiltT - RS.tilt) * 0.12;
    RS.scale += (RS.scaleT - RS.scale) * 0.15;
    RS.spread += (RS.spreadT - RS.spread) * 0.12;
    ring.style.transform = "scale(" + RS.scale.toFixed(4) + ") rotateX(" + RS.tilt.toFixed(2) + "deg) rotateY(" + RS.angle.toFixed(2) + "deg)";
    if (Math.abs(RS.spread - lastSpread) > 0.3) { placeJurors(); lastSpread = RS.spread; }
    requestAnimationFrame(frame);
  }
  function startRaf() { if (!rafOn) { rafOn = true; requestAnimationFrame(frame); } }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) { RS.visible = es[0].isIntersecting; if (RS.visible) startRaf(); }).observe(ringStage);
  }
  startRaf();

  var px = 0, py = 0, sx = 0, sy = 0, moved = 0, lastT = 0, holdT = null, pid = null, hinted = false;
  function hideHint() { if (!hinted) { hinted = true; ringHint.classList.add("gone"); } }
  function flipCard(j) {
    if (!j || running) return;
    j.classList.toggle("flipped");
    if (!reduce) { j.classList.remove("pop"); void j.offsetWidth; j.classList.add("pop"); }
  }
  ringStage.addEventListener("pointerdown", function (e) {
    if (pid !== null) return;
    pid = e.pointerId; RS.dragging = true; moved = 0;
    px = sx = e.clientX; py = sy = e.clientY; lastT = performance.now();
    RS.vel = 0; RS.scaleT = 1.04;
    ringStage.classList.add("grabbing");
    try { ringStage.setPointerCapture(pid); } catch (err) {}
    clearTimeout(holdT);
    holdT = setTimeout(function () {
      if (moved < 8 && RS.dragging) {
        RS.held = true; RS.spreadT = 70; RS.scaleT = 1.08;
        ringStage.classList.add("held");
        if (navigator.vibrate) { try { navigator.vibrate(12); } catch (err) {} }
      }
    }, 380);
    hideHint();
  });
  ringStage.addEventListener("pointermove", function (e) {
    if (e.pointerId !== pid || !RS.dragging) return;
    var now = performance.now(), dx = e.clientX - px, dy = e.clientY - py, dt = Math.max(now - lastT, 8);
    moved += Math.abs(dx) + Math.abs(dy);
    var d = dx * 0.42;
    RS.angle += d;
    RS.vel = RS.vel * 0.6 + (d * 16 / dt) * 0.4;
    RS.tiltT = Math.max(-38, Math.min(22, -10 - (e.clientY - sy) * 0.12));
    px = e.clientX; py = e.clientY; lastT = now;
    if (moved >= 8 && !RS.held) clearTimeout(holdT);
  });
  function release(e) {
    if (e.pointerId !== pid) return;
    clearTimeout(holdT);
    var wasTap = moved < 8 && !RS.held && e.type === "pointerup";
    RS.dragging = false; pid = null;
    RS.vel = Math.max(-14, Math.min(14, RS.vel));
    if (performance.now() - lastT > 90) RS.vel *= 0.3;
    RS.tiltT = -10; RS.scaleT = 1; RS.spreadT = 0; RS.held = false;
    ringStage.classList.remove("grabbing", "held");
    if (wasTap) {
      var hit = document.elementFromPoint(e.clientX, e.clientY);
      flipCard(hit && hit.closest ? hit.closest(".juror") : null);
    }
  }
  ringStage.addEventListener("pointerup", release);
  ringStage.addEventListener("pointercancel", release);
  ringStage.addEventListener("lostpointercapture", function (e) { if (e.pointerId === pid) release(e); });
  ringStage.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") { RS.vel -= 4; e.preventDefault(); hideHint(); }
    if (e.key === "ArrowRight") { RS.vel += 4; e.preventDefault(); hideHint(); }
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      var a = ((-RS.angle % 360) + 360) % 360, idx = Math.round(a / 30) % 12;
      flipCard(jurorEls[idx]);
    }
  });

  var ratingsEl = $("#ratings"), bars = [];
  RATINGS.forEach(function (r) {
    var row = el("div", "rate"); row.appendChild(el("span", null, r[0]));
    var bar = el("span", "bar"), fill = el("i"); bar.appendChild(fill); row.appendChild(bar);
    row.appendChild(el("span", null, "–")); ratingsEl.appendChild(row); bars.push([fill, row.lastChild, r[1]]);
  });

  var steps = $$("#trialSteps li"), tally = $("#tally"), verdict = $("#verdict"), runBtn = $("#runTrial");
  function setTally(ng, g, ie) {
    tally.textContent = "";
    tally.appendChild(el("span", "g", g + " CUT")); tally.appendChild(document.createTextNode(" · "));
    tally.appendChild(el("span", "ie", (ie || 0) + " REWRITTEN")); tally.appendChild(document.createTextNode(" · "));
    tally.appendChild(el("span", "ng", ng + " KEPT"));
  }
  function resetTrial() {
    steps.forEach(function (s) { s.classList.remove("lit"); });
    jurorEls.forEach(function (j) { j.classList.remove("flipped"); });
    bars.forEach(function (b) { b[0].style.width = "0"; b[1].textContent = "–"; });
    verdict.classList.remove("show"); setTally(0, 0, 0);
  }
  runBtn.addEventListener("click", function () {
    if (running) return; running = true; runBtn.disabled = true; resetTrial();
    RS.paused = true;
    var t = 0, gap = reduce ? 60 : 700, ng = 0, g = 0, ie = 0;
    steps.slice(0, 3).forEach(function (s, k) { setTimeout(function () { s.classList.add("lit"); }, t + k * gap); });
    t += 3 * gap;
    setTimeout(function () { steps[3].classList.add("lit"); RS.paused = false; }, t);
    JURORS.forEach(function (d, i) {
      setTimeout(function () {
        jurorEls[i].classList.add("flipped");
        if (d[2] === "NG") ng++; else if (d[2] === "G") g++; else ie++;
        setTally(ng, g, ie);
      }, t + 200 + i * (reduce ? 30 : 380));
    });
    t += 200 + JURORS.length * (reduce ? 30 : 380) + 400;
    setTimeout(function () {
      steps[4].classList.add("lit"); RS.paused = true;
      verdict.textContent = "";
      verdict.appendChild(document.createTextNode("CLEAN"));
      verdict.appendChild(el("small", null, "Tells 14 → 0 · " + g + " cut · " + ie + " rewritten · " + ng + " technical terms kept"));
      verdict.classList.add("show");
      bars.forEach(function (b, k) { setTimeout(function () { b[0].style.width = (b[2] * 10) + "%"; b[1].textContent = b[2]; }, k * 90); });
    }, t);
    setTimeout(function () {
      verdict.classList.remove("show"); RS.paused = false;
      running = false; runBtn.disabled = false; runBtn.textContent = "✂️ Run it again";
    }, t + 4200);
  });

  /* ---------------- TREE / RULES / TIMELINE ---------------- */
  var tree = $("#tree");
  TREE.forEach(function (r, i) {
    var d = el("div", r[0] === "d" ? "d" : "f" + (r[3] ? " hl" : ""));
    var name = r[1];
    var m = name.match(/^([├└─\s]*)(.*)$/);
    d.appendChild(document.createTextNode(m[1]));
    d.appendChild(r[0] === "f" ? el("b", null, m[2]) : document.createTextNode(m[2]));
    if (r[2]) d.appendChild(el("span", "d", "  " + r[2]));
    d.style.transitionDelay = (i * 70) + "ms";
    tree.appendChild(d);
  });

  var rg = $("#rulesGrid");
  RULES.forEach(function (r, i) {
    var b = el("button", "rule reveal"); b.type = "button";
    b.setAttribute("aria-label", "Rule " + (i + 1) + ": " + r[0] + ". " + r[1]);
    var inn = el("div", "rin"), fc = el("div", "fc"), bc = el("div", "bc", r[1]);
    fc.appendChild(el("span", "n", String(i + 1).padStart(2, "0")));
    fc.appendChild(el("h3", null, r[0]));
    inn.appendChild(fc); inn.appendChild(bc); b.appendChild(inn);
    b.addEventListener("click", function () { b.classList.toggle("flip"); });
    b.style.transitionDelay = (i % 4) * 60 + "ms";
    rg.appendChild(b);
  });

  var tl = $("#tl");
  TIMELINE.forEach(function (r) {
    var d = el("div", "tl reveal" + (r[3] ? " freeze" : ""));
    d.appendChild(el("span", "t", r[0])); d.appendChild(el("h3", null, r[1])); d.appendChild(el("p", null, r[2]));
    tl.appendChild(d);
  });

  /* ---------------- TABS ---------------- */
  var tabs = $$(".tab");
  function selectTab(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab, p = document.getElementById(t.getAttribute("aria-controls"));
      t.setAttribute("aria-selected", on ? "true" : "false"); t.tabIndex = on ? 0 : -1;
      p.hidden = !on;
      if (on && !reduce) { p.classList.remove("anim"); void p.offsetWidth; p.classList.add("anim"); }
    });
    if (focus) tab.focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { selectTab(t); });
    t.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") selectTab(tabs[(i + 1) % tabs.length], true);
      if (e.key === "ArrowLeft") selectTab(tabs[(i - 1 + tabs.length) % tabs.length], true);
    });
  });

  /* ---------------- REVEAL ON SCROLL ---------------- */
  var targets = $$(".reveal, .tree");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: .12, rootMargin: "0px 0px -40px 0px" });
    targets.forEach(function (t) { io.observe(t); });
  } else targets.forEach(function (t) { t.classList.add("in"); });

  /* ---------------- scanner rules (mirror of scripts/scan.py) ---------------- */
  var WORDS = {
    delve: "examine", delves: "examines", delved: "examined", delving: "examining",
    underscore: "show", underscores: "shows", underscored: "showed", underscoring: "showing",
    showcase: "show", showcases: "shows", showcased: "showed", showcasing: "showing",
    pivotal: "important / key", crucial: "important (say why)", vital: "important", paramount: "most important",
    intricate: "complex", multifaceted: "complex (name the parts)", nuanced: "detailed",
    meticulous: "careful", meticulously: "carefully", comprehensive: "full / detailed", notably: "(delete)",
    utilize: "use", utilizes: "uses", utilized: "used", utilizing: "using",
    facilitate: "help / enable", facilitates: "helps", bolster: "support", foster: "support", fosters: "supports",
    enhance: "improve", enhances: "improves", enhancing: "improving",
    realm: "field / area", landscape: "field (unless technical)", tapestry: "(delete)", insights: "findings",
    garner: "receive", garnered: "received", boasts: "has", commendable: "(say what was done)",
    noteworthy: "(say why)", remarkable: "(say what)", seamless: "(describe behaviour)", seamlessly: "(delete)",
    groundbreaking: "new (show evidence)", "cutting-edge": "recent", revolutionary: "new",
    revolutionize: "change (say how)", revolutionise: "change (say how)", transformative: "(say what changed)",
    holistic: "(describe approach)", synergy: "(describe interaction)", embark: "begin", unveil: "show",
    unlock: "enable", harness: "use", myriad: "many", plethora: "many", navigate: "handle", navigating: "handling",
    moreover: "also / (delete)", furthermore: "also / (delete)", additionally: "also / (delete)",
    arguably: "(state your claim)", invaluable: "useful (say how)", testament: "(rewrite)"
  };
  var CHECK = { robust: 1, significant: 1, significantly: 1, leverage: 1, paradigm: 1, framework: 1, novel: 1 };
  var RULES = [
    { t: "stock-phrase", fix: "state the actual subject, result or citation", re: [
      /in today'?s (fast[- ]paced|ever[- ]evolving|digital|modern) (world|era|landscape)/gi,
      /it is (important|worth|crucial) (to note|noting|mentioning) that/gi, /it should be noted that/gi,
      /plays? an? (crucial|pivotal|vital|key|significant) role/gi, /a testament to/gi,
      /(stands|serves) as a (testament|reminder|cornerstone)/gi, /rich tapestry/gi, /intricate interplay/gi,
      /at the end of the day/gi, /when it comes to/gi, /in the (realm|landscape|arena) of/gi, /let'?s (dive|delve)/gi,
      /shed(s|ding)? light on/gi, /pav(e|es|ed|ing) the way/gi, /opens? (up )?new avenues/gi,
      /a growing body of (literature|research|evidence)/gi, /garnered (significant|considerable|increasing) attention/gi,
      /bridg(e|es|ing) the gap/gi, /valuable insights/gi, /underscores? the (need|importance)/gi,
      /highlights? the importance/gi, /a comprehensive (analysis|overview|review|study)/gi, /game[- ]changer/gi,
      /double[- ]edged sword/gi, /navigat(e|ing) the complexities/gi ] },
    { t: "chatbot", fix: "delete", re: [ /certainly!/gi, /great question/gi, /i hope this helps/gi, /let me know if/gi,
      /as an ai( language model)?/gi, /(as of|since) my (last|knowledge) (update|cutoff)/gi, /feel free to/gi,
      /\[(insert|add|citation needed|your)[^\]]*\]/gi ] },
    { t: "hedge-stack", fix: "use one hedge", re: [ /\b(may|might|could) (potentially|possibly|perhaps|conceivably)\b/gi ] },
    { t: "not-only", fix: "max one per paper", re: [ /\bnot only\b[^.]{0,80}\bbut also\b/gi, /\bit'?s not (just|merely|only)\b/gi ] },
    { t: "ing-tail", fix: "delete, or make a separate evidenced sentence", re: [ /,\s+(highlighting|underscoring|emphasizing|emphasising|showcasing|reflecting|demonstrating|illustrating|signaling|signalling|reinforcing|cementing)\b/gi ] },
    { t: "serves-as", fix: "use 'is'", re: [ /\b(serves|stands|acts) as\b/gi ] },
    { t: "vague-attribution", fix: "add a citation or cut", re: [ /\b(experts|researchers|scholars|studies|research) (agree|argue|suggest|show|have shown|indicate)\b/gi ] },
    { t: "markdown", fix: "remove formatting", re: [ /\*\*[^*\n]+\*\*/g, /^#{1,6}\s.*$/gm ] },
    { t: "em-dash", fix: "comma, colon, parentheses or new sentence", re: [ /—/g, / – /g ] },
    { t: "odd-unicode", fix: "plain text", re: [ /[→←✓✔✅•▪►★🚀✨💡📌]/g ] }
  ];

  function scan(text) {
    var spans = [];
    RULES.forEach(function (r) {
      r.re.forEach(function (re) {
        re.lastIndex = 0; var m;
        while ((m = re.exec(text)) !== null) {
          if (!m[0].length) { re.lastIndex++; continue; }
          spans.push({ s: m.index, e: m.index + m[0].length, t: r.t, fix: r.fix, m: m[0] });
        }
      });
    });
    var wre = /[A-Za-z][A-Za-z-]+/g, w;
    while ((w = wre.exec(text)) !== null) {
      var lw = w[0].toLowerCase();
      if (WORDS[lw]) spans.push({ s: w.index, e: w.index + w[0].length, t: "tell-word", fix: WORDS[lw], m: w[0] });
      else if (CHECK[lw]) spans.push({ s: w.index, e: w.index + w[0].length, t: "check", fix: "keep only if technical", m: w[0] });
    }
    spans.sort(function (a, b) { return a.s - b.s || (b.e - b.s) - (a.e - a.s); });
    return spans;
  }

  function rhythm(text) {
    var body = text.replace(/\s+/g, " ");
    var sents = body.split(/(?<=[.!?])\s+(?=[A-Z"“(])/).filter(function (s) { return s.split(" ").length > 2; });
    if (sents.length < 5) return null;
    var L = sents.map(function (s) { return s.split(" ").length; });
    var mean = L.reduce(function (a, b) { return a + b; }, 0) / L.length;
    var sd = Math.sqrt(L.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0) / L.length);
    return { n: L.length, mean: mean, v: sd / mean };
  }

  function render(text) {
    var spans = scan(text);
    var real = spans.filter(function (s) { return s.t !== "check"; });
    var words = Math.max(text.trim().split(/\s+/).filter(Boolean).length, 1);
    var per = real.length * 1000 / words;
    var rating = !text.trim() ? "waiting" : per < 2 ? "CLEAN" : per < 6 ? "LIGHT" : "HEAVY";

    $("#scanCount").textContent = text.trim() ? String(real.length) : "–";
    var pill = $("#scanRating");
    pill.textContent = rating;
    pill.className = "spill " + (rating === "waiting" ? "" : rating.toLowerCase());

    // chips
    var counts = {};
    spans.forEach(function (s) { counts[s.t] = (counts[s.t] || 0) + 1; });
    var chips = $("#scanChips"); chips.textContent = "";
    Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; }).forEach(function (k) {
      var c = document.createElement("span"); c.textContent = k + ": " + counts[k]; chips.appendChild(c);
    });
    var rh = rhythm(text);
    if (rh) {
      var c2 = document.createElement("span");
      c2.textContent = "rhythm: " + (rh.v < 0.3 ? "uniform, vary sentence length" : "ok") + " (" + rh.n + " sentences)";
      chips.appendChild(c2);
    }

    // highlighted text (non-overlapping), built safely with text nodes
    var marked = $("#scanMarked"); marked.textContent = "";
    var p = document.createElement("p"); marked.appendChild(p);
    var pos = 0;
    spans.forEach(function (s) {
      if (s.s < pos) return;
      appendText(p, text.slice(pos, s.s));
      var mk = document.createElement("mark");
      mk.className = "t-" + s.t; mk.title = s.t + " → " + s.fix; mk.textContent = text.slice(s.s, s.e);
      p.appendChild(mk); pos = s.e;
    });
    appendText(p, text.slice(pos));
    if (!text.trim()) { p.className = "muted"; p.textContent = "Highlighted text appears here."; }

    // hit list
    var ul = $("#scanHits"); ul.textContent = "";
    spans.slice(0, 120).forEach(function (s) {
      var li = document.createElement("li");
      var k = document.createElement("span"); k.className = "k"; k.textContent = s.t;
      var d = document.createElement("span");
      d.textContent = "“" + s.m.trim().slice(0, 60) + "”  ";
      var f = document.createElement("span"); f.className = "fx"; f.textContent = "→ " + s.fix;
      d.appendChild(f); li.appendChild(k); li.appendChild(d); ul.appendChild(li);
    });
  }
  function appendText(parent, str) {
    var parts = str.split("\n");
    parts.forEach(function (part, i) {
      if (i > 0) parent.appendChild(document.createElement("br"));
      if (part) parent.appendChild(document.createTextNode(part));
    });
  }

  var SAMPLE = "In today's fast-paced world, artificial intelligence plays a pivotal role in healthcare — transforming diagnosis, treatment, and research. This study delves into the intricate interplay between data and outcomes, highlighting the importance of robust models.\n\nMoreover, it is important to note that experts agree this may potentially revolutionize medicine. Not only does it improve accuracy, but also it reduces cost. The framework serves as a testament to innovation.\n\n**Key finding:** the results underscore the need for further research. I hope this helps!";

  var ta = $("#scanText");
  if (ta) {
    $("#scanBtn").addEventListener("click", function () { render(ta.value); });
    $("#sampleBtn").addEventListener("click", function () { ta.value = SAMPLE; render(SAMPLE); });
    $("#clearBtn").addEventListener("click", function () { ta.value = ""; render(""); ta.focus(); });
    var timer;
    ta.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(function () { render(ta.value); }, 350); });
  }

})();
