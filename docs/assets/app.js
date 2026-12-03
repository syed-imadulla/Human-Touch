/* Human Touch site: vanilla JS, no dependencies, no network calls. */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  var SVGNS = "http://www.w3.org/2000/svg";
  function icon(id, cls) { var s = document.createElementNS(SVGNS, "svg"); s.setAttribute("class", cls || "ic"); s.setAttribute("aria-hidden", "true"); var u = document.createElementNS(SVGNS, "use"); u.setAttribute("href", "#i-" + id); s.appendChild(u); return s; }
  function setBtn(b, id, text, cls) { b.textContent = ""; b.appendChild(icon(id, cls)); b.appendChild(document.createTextNode(" " + text)); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  /* ---------------- toast + copy ---------------- */
  var toastEl = $("#toast"), toastT;
  function toast(m) { toastEl.textContent = m; toastEl.classList.add("show"); clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove("show"); }, 1600); }
  var PROMPT = "You are my writing editor. Edit the text I paste next so it is clear, specific, well-calibrated and in my own voice, without changing its meaning.\n\nRules: Never invent facts, numbers, citations, quotes or personal stories; put [placeholders] where details are missing. Keep my claims and certainty level (may stays may). Keep technical terms exactly (significant, robust, leverage, power, bias). Use zero em dashes in research papers. Replace inflated words (delve, underscore, showcase, pivotal, crucial, intricate, multifaceted, meticulous, comprehensive, leverage, utilize, facilitate, enhance, foster, realm, landscape, tapestry, insights, garner, myriad, plethora, moreover, furthermore, additionally) with plain ones. Cut stock phrases (\"in today's fast-paced world\", \"it is important to note that\", \"plays a pivotal role\", \"a testament to\", \"shed light on\", \"paving the way\", \"a growing body of literature\", \"underscores the need\"). Avoid \"not only… but also\", rule-of-three lists, trailing \"…, highlighting the importance of\" clauses, \"serves as\" (use \"is\"), stacked hedges (\"may potentially\"), vague attribution (\"experts agree\" without a citation), chatbot phrases, bold labels and markdown. Match each claim to its evidence: state results plainly, hedge inferences once, flag speculation. State the author's stance and limitations. Vary sentence length naturally; no deliberate errors.\n\nReturn: (1) the revised text, (2) 3–6 bullets on what changed, (3) flags for me: unsupported claims, citations to check, placeholders, possible meaning shifts, (4) for academic work, a short AI-use disclosure statement and where it usually goes.\n\nReply \"Ready, paste your text\" and wait.";
  $("#promptText").textContent = PROMPT;
  $$("[data-copy],[data-copy-from]").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = b.getAttribute("data-copy");
      if (!t) { var s = document.getElementById(b.getAttribute("data-copy-from")); t = s ? s.textContent : ""; }
      var ok = function () { toast("Copied ✓"); b.textContent = "copied"; setTimeout(function () { b.textContent = "copy"; }, 1400); };
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(ok, ok); else ok();
    });
  });

  /* ---------------- ink progress + active nav ---------------- */
  var bar = $("#inkBar"), nib = $("#inkNib"), links = $$(".nav nav a");
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight, p = h > 0 ? y / h * 100 : 0;
    bar.style.width = p + "%"; nib.style.left = p + "%";
    var cur = null;
    links.forEach(function (a) { var s = document.querySelector(a.getAttribute("href")); if (s && s.getBoundingClientRect().top < 140) cur = a; });
    links.forEach(function (a) { a.classList.toggle("active", a === cur); });
  }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---------------- reveal + count-up ---------------- */
  function countUp(b) {
    var to = +b.getAttribute("data-count"), suf = b.getAttribute("data-suffix") || "", t0 = null;
    if (reduce || to === 0) { b.textContent = to + suf; return; }
    function step(t) { if (!t0) t0 = t; var k = Math.min((t - t0) / 1200, 1), e = 1 - Math.pow(1 - k, 3); b.textContent = Math.round(to * e) + suf; if (k < 1) requestAnimationFrame(step); }
    requestAnimationFrame(step);
  }
  var io = null, targets = $$(".reveal"), counts = $$("[data-count]");
  if ("IntersectionObserver" in window && !reduce) {
    io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        if (e.target.hasAttribute("data-count")) countUp(e.target); else e.target.classList.add("in");
        io.unobserve(e.target);
      });
    }, { threshold: .15, rootMargin: "0px 0px -40px 0px" });
    targets.concat(counts).forEach(function (t) { io.observe(t); });
  } else { targets.forEach(function (t) { t.classList.add("in"); }); counts.forEach(countUp); }

  /* ---------------- typed prompt ---------------- */
  var typedEl = $("#typed"), prompts = ["human-touch Tighten this abstract for Elsevier", "human-touch Review my LinkedIn post", "human-touch Make this email to my HOD polite", "human-touch Check my IEEE references", "human-touch Clean up my translated draft"];
  if (reduce) typedEl.textContent = prompts[0];
  else (function loop(i, j, del) {
    var w = prompts[i]; typedEl.textContent = w.slice(0, j);
    if (!del && j < w.length) return setTimeout(loop, 55, i, j + 1, false);
    if (!del) return setTimeout(loop, 1500, i, j, true);
    if (j > 0) return setTimeout(loop, 22, i, j - 1, true);
    setTimeout(loop, 300, (i + 1) % prompts.length, 0, false);
  })(0, 0, false);

  /* ---------------- 3D desk: tilt + live red-pen edit ---------------- */
  var desk = $("#desk"), stack = $("#stack"), sheet = $("#sheet"), pen = $("#pen"), countEl = $("#tellCount"), stamp = $("#stamp");
  var BASE = "rotateX(14deg) rotateY(-16deg) rotateZ(2deg)";
  if (!reduce && desk) {
    desk.addEventListener("pointermove", function (e) {
      var r = desk.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      stack.style.transform = "rotateX(" + (14 - y * 18) + "deg) rotateY(" + (-16 + x * 26) + "deg) rotateZ(2deg)";
    });
    desk.addEventListener("pointerleave", function () { stack.style.transform = BASE; });
  }
  var draftEl = $("#draft"), DRAFT_HTML = draftEl.innerHTML;
  function movePen(target) {
    var sr = stack.getBoundingClientRect(), tr = target.getBoundingClientRect();
    pen.style.left = (tr.right - sr.left - 6) + "px"; pen.style.top = (tr.top - sr.top - 46) + "px";
  }
  async function typeFix(span, text) {
    var f = el("span", "fix"); span.after(f);
    for (var k = 1; k <= text.length; k++) { f.textContent = text.slice(0, k); movePen(f); await sleep(reduce ? 0 : 38); }
    f.classList.add("done"); return f;
  }
  var deskVisible = true;
  if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { deskVisible = es[0].isIntersecting; }).observe(desk);
  async function editLoop() {
    while (true) {
      draftEl.innerHTML = DRAFT_HTML; stamp.classList.remove("on");
      var tells = $$(".tell", draftEl), n = tells.length;
      countEl.textContent = n; countEl.classList.remove("zero");
      await sleep(1200);
      for (var i = 0; i < tells.length; i++) {
        while (!deskVisible) await sleep(400);
        var t = tells[i]; movePen(t);
        t.classList.add("active"); await sleep(reduce ? 50 : 650);
        t.classList.remove("active"); t.classList.add("struck"); await sleep(reduce ? 50 : 450);
        var fix = t.getAttribute("data-fix");
        t.classList.add("gone");
        if (fix) await typeFix(t, fix);
        n--; countEl.textContent = n; if (n === 0) countEl.classList.add("zero");
        await sleep(250);
      }
      stamp.classList.add("on");
      pen.style.left = "78%"; pen.style.top = "70%";
      await sleep(4200);
    }
  }
  if (desk) editLoop();

  /* ---------------- spot-the-tells game ---------------- */
  var GAME = [
    ["In today's rapidly evolving landscape", "start with the subject"],
    ["—", "comma or new sentence"],
    ["delves into", "examines"],
    ["intricate", "(cut)"],
    ["comprehensive", "say what it covers"],
    ["showcases", "shows"],
    ["novel insights", "the actual finding"],
    [", highlighting the importance of surveillance", "cut, or give evidence"],
    ["Moreover", "(cut)"],
    ["experts agree", "cite who"],
    ["may potentially", "may"],
    ["pave the way for future research", "name the next study"],
    ["I hope this helps!", "chatbot leftover"]
  ];
  var gameEl = $("#game"), GAME_TEXT = gameEl.textContent, found = 0, ringFill = $("#ringFill"), gameMsg = $("#gameMsg");
  $("#total").textContent = GAME.length;
  function buildGame() {
    gameEl.textContent = ""; found = 0; updateScore();
    var txt = GAME_TEXT, pos = 0, spans = [];
    GAME.forEach(function (g, i) { var at = txt.indexOf(g[0]); if (at >= 0) spans.push([at, at + g[0].length, i]); });
    spans.sort(function (a, b) { return a[0] - b[0]; });
    spans.forEach(function (s) {
      if (s[0] > pos) gameEl.appendChild(document.createTextNode(txt.slice(pos, s[0])));
      var sp = el("span", "g-tell", txt.slice(s[0], s[1])); sp.setAttribute("data-i", s[2]); sp.tabIndex = 0; sp.setAttribute("role", "button");
      sp.addEventListener("click", function (e) { hit(sp, e); });
      sp.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); hit(sp); } });
      gameEl.appendChild(sp); pos = s[1];
    });
    gameEl.appendChild(document.createTextNode(txt.slice(pos)));
    gameMsg.textContent = "Click a phrase to cross it out.";
  }
  function updateScore() {
    var k = found / GAME.length; ringFill.style.strokeDashoffset = 327 * (1 - k);
    ringFill.classList.toggle("full", found === GAME.length); $("#found").textContent = found;
  }
  function note(sp) { var i = +sp.getAttribute("data-i"); var nn = el("span", "fixnote", "→ " + GAME[i][1]); sp.appendChild(nn); setTimeout(function () { if (nn.parentNode) nn.remove(); }, 1600); }
  function hit(sp, e) {
    if (sp.classList.contains("got")) return;
    sp.classList.add("got"); found++; updateScore(); note(sp);
    if (e && !reduce) { var b = el("span", "burst", "+1"); b.style.left = e.clientX + "px"; b.style.top = e.clientY - 20 + "px"; document.body.appendChild(b); setTimeout(function () { b.remove(); }, 900); }
    var msgs = ["Nice eye.", "Keep going.", "You're getting it.", "Sharp!", "Almost there."];
    gameMsg.textContent = found === GAME.length ? "All " + GAME.length + " found. That's exactly what Human Touch removes." : msgs[found % msgs.length] + " " + (GAME.length - found) + " left.";
  }
  $("#revealBtn").addEventListener("click", function () {
    $$(".g-tell", gameEl).forEach(function (sp, k) { if (!sp.classList.contains("got")) setTimeout(function () { sp.classList.add("shown", "got"); found++; updateScore(); }, reduce ? 0 : k * 120); });
    setTimeout(function () { gameMsg.textContent = GAME.length + " tells in 52 words. Human Touch would cut, rewrite or cite every one."; }, reduce ? 0 : GAME.length * 120);
  });
  $("#resetGame").addEventListener("click", buildGame);
  buildGame();

  /* ---------------- ink trail ---------------- */
  var PASSES = [
    ["scan", "scan", "Count every tell first", "A baseline, so you can see exactly what improved.", ["Runs scripts/scan.py on .txt, .md or .docx", "Counts em dashes, tell words, stock phrases, chatbot leftovers", "Checks sentence rhythm and repeated openers"], "Tells: 14"],
    ["genre", "genre", "Know what it is", "A methods section and an email shouldn't sound alike.", ["Paper, thesis, abstract, email, post, docs or script", "Loads the matching guide", "Notes the journal, university or platform"], "genre + venue"],
    ["point", "point", "Find the actual point", "What do you claim, and on what evidence?", ["Maps each claim to its evidence", "Never adds evidence you didn't give", "Marks claims with no support yet"], "claim map"],
    ["structure", "structure", "Every section does its job", "IMRaD moves for papers, the ask up front for emails.", ["Introduction: territory → gap → this paper", "Results report; Discussion interprets", "Openings start with the question, endings with the implication"], "clear structure"],
    ["calibrate", "calibrate", "Match claims to evidence", "State results. Hedge inferences once. Flag speculation.", ["Hedging ladder: state · suggest · may also · possibly", "Removes 'may potentially' and 'clearly proves'", "Adds your stance where the text is vague"], "calibrated claims"],
    ["specify", "specify", "Numbers, not hype", "'Plays a crucial role' becomes the effect size.", ["Your number, mechanism or citation", "A [placeholder] when the detail is missing", "Never invents a fact or reference"], "[placeholders]"],
    ["cut", "cut", "Remove the fingerprints", "The full pattern list, every time.", ["Zero em dashes in papers", "40+ tell words swapped: delve, underscore, pivotal, realm…", "Keeps significant, robust, leverage when technical"], "clean wording"],
    ["rhythm", "rhythm", "Read it aloud", "Natural cadence without forced fragments.", ["Mixes short and long sentences", "Breaks repeated openers", "Re-checks may / will / must"], "final wording"],
    ["rescan", "re-scan", "Prove it's clean", "Scan again and report before → after.", ["Runs the scanner on the revised text", "Fixes anything left", "Reports the count in the change list"], "Tells: 14 → 0"],
    ["integrity", "integrity", "Flags + disclosure", "Honest about what changed and what you must check.", ["Lists unverifiable claims and citations", "APA · IEEE · Vancouver · Harvard checks (flags only)", "AI-use disclosure for your journal or university"], "flags · disclosure"]
  ];
  var nodesEl = $("#nodes"), ink = $("#trailInk"), card = $("#passCard"), nodeEls = [], curPass = 0, playT = null;
  var LEN = ink.getTotalLength(); ink.style.strokeDasharray = LEN; ink.style.strokeDashoffset = LEN;
  var base = $("#trailBase");
  function placeNodes() {
    var svg = $(".trail-svg"), w = svg.clientWidth, h = svg.clientHeight;
    PASSES.forEach(function (p, i) {
      var pt = base.getPointAtLength(LEN * i / (PASSES.length - 1));
      nodeEls[i].style.left = (pt.x / 1000 * w) + "px"; nodeEls[i].style.top = (pt.y / 220 * h) + "px";
      nodeEls[i].classList.toggle("up", pt.y < 110);
    });
  }
  PASSES.forEach(function (p, i) {
    var b = el("button", "node"); b.type = "button"; b.setAttribute("aria-label", "Pass " + (i + 1) + ": " + p[1]);
    b.appendChild(icon(p[0], "ic node-ic")); b.appendChild(el("small", null, String(i + 1).padStart(2, "0") + " " + p[1]));
    b.addEventListener("click", function () { stopPlay(); showPass(i); });
    nodesEl.appendChild(b); nodeEls.push(b);
  });
  placeNodes(); window.addEventListener("resize", placeNodes);
  function showPass(i) {
    curPass = (i + PASSES.length) % PASSES.length; var p = PASSES[curPass];
    ink.style.strokeDashoffset = LEN * (1 - curPass / (PASSES.length - 1));
    nodeEls.forEach(function (n, k) { n.classList.toggle("on", k === curPass); n.classList.toggle("done", k < curPass); });
    card.textContent = "";
    var inn = el("div", "pass-in"), main = el("div");
    main.appendChild(el("span", "ph", "Pass " + (curPass + 1) + " of " + PASSES.length + " · " + p[1]));
    var h3 = el("h3"); var hi = el("span", "h3-ic"); hi.appendChild(icon(p[0])); h3.appendChild(hi); h3.appendChild(document.createTextNode(p[2])); main.appendChild(h3);
    main.appendChild(el("p", "tagline", p[3]));
    var ul = el("ul"); p[4].forEach(function (d) { ul.appendChild(el("li", null, d)); }); main.appendChild(ul);
    var aside = el("aside"), a1 = el("div"), a2 = el("div");
    a1.appendChild(el("b", null, "Produces")); a1.appendChild(el("span", "out", p[5]));
    a2.appendChild(el("b", null, "Next"));
    a2.appendChild(el("span", null, curPass < PASSES.length - 1 ? "→ " + PASSES[curPass + 1][1] : "You get: text · changes · flags · disclosure"));
    aside.appendChild(a1); aside.appendChild(a2);
    inn.appendChild(main); inn.appendChild(aside); card.appendChild(inn);
    if (!reduce) inn.classList.add("flip");
  }
  var playBtn = $("#playEdit");
  function stopPlay() { clearInterval(playT); playT = null; setBtn(playBtn, "play", "Play the edit", "ic fill"); }
  playBtn.addEventListener("click", function () {
    if (playT) return stopPlay();
    if (curPass >= PASSES.length - 1) showPass(0);
    setBtn(playBtn, "pause", "Pause");
    playT = setInterval(function () { if (curPass >= PASSES.length - 1) return stopPlay(); showPass(curPass + 1); }, 2200);
  });
  $("#prevPass").addEventListener("click", function () { stopPlay(); showPass(curPass - 1); });
  $("#nextPass").addEventListener("click", function () { stopPlay(); showPass(curPass + 1); });
  document.addEventListener("keydown", function (e) {
    var t = e.target.tagName; if (t === "INPUT" || t === "TEXTAREA") return;
    var r = $("#edit").getBoundingClientRect(); if (r.top > innerHeight || r.bottom < 0) return;
    if (e.key === "ArrowRight") { stopPlay(); showPass(curPass + 1); }
    if (e.key === "ArrowLeft") { stopPlay(); showPass(curPass - 1); }
  });
  showPass(0);

  /* ---------------- page turn ---------------- */
  var leaf = $("#leaf");
  function turn() { leaf.classList.remove("turning"); void leaf.offsetWidth; leaf.classList.add("turning"); leaf.classList.toggle("turned"); $("#flipPage span").textContent = leaf.classList.contains("turned") ? "Turn back" : "Turn the page"; }
  leaf.addEventListener("click", turn); $("#flipPage").addEventListener("click", turn);
  if ("IntersectionObserver" in window && !reduce) {
    var once = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { setTimeout(function () { if (!leaf.classList.contains("turned")) turn(); }, 1400); once.disconnect(); } }, { threshold: .6 });
    once.observe(leaf);
  }

  /* ---------------- rules board ---------------- */
  var RULES = [
    ["Never invent", "No facts, numbers, citations, quotes or stories you didn't supply. Gaps become [placeholders]."],
    ["Keep the meaning", "Your claims and certainty stay yours. May stays may; will stays will."],
    ["Keep technical terms", "Significant, robust, leverage, power, bias: never swapped for 'friendlier' words."],
    ["Zero em dashes", "In research papers, unless the journal's house style uses them."],
    ["Specific beats decorative", "A number, a mechanism or a citation instead of 'crucial role'."],
    ["Calibrated, not timid", "State results, hedge inferences once, flag speculation."],
    ["Say what you think", "Your stance and your limitations, stated plainly."],
    ["Useful signposting stays", "'However' and 'Section 3 shows' do real work. 'Moreover' chains don't."],
    ["Clarity over variety", "Short, direct sentences are fine, especially for non-native writers."],
    ["Flag, don't fix, citations", "It checks consistency. It never rewrites references from memory."],
    ["Disclose honestly", "Academic edits end with a ready-to-paste AI-use statement."],
    ["No disguise tricks", "No fake typos or random breaks to 'look human'. Good writing, not camouflage."]
  ];
  var board = $("#board");
  RULES.forEach(function (r, i) {
    var c = el("div", "card3d reveal"), in3 = el("div", "in3"), fc = el("div", "fc"), bc = el("div", "bc", r[1]);
    c.appendChild(el("span", "pin"));
    fc.appendChild(el("span", "n", "No. " + String(i + 1).padStart(2, "0"))); fc.appendChild(el("h3", null, r[0]));
    in3.appendChild(fc); in3.appendChild(bc); c.appendChild(in3);
    var btn = el("button"); btn.setAttribute("aria-label", "Rule " + (i + 1) + ": " + r[0] + ". " + r[1]);
    btn.addEventListener("click", function () { c.classList.toggle("flip"); }); c.appendChild(btn);
    c.style.transitionDelay = (i % 4) * 70 + "ms";
    board.appendChild(c);
    if (io && !reduce) io.observe(c); else c.classList.add("in");
  });

  /* ---------------- tabs ---------------- */
  var tabBtns = $$(".tabs button");
  tabBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      tabBtns.forEach(function (x) { x.classList.remove("on"); x.setAttribute("aria-selected", "false"); var pn = document.getElementById("tab-" + x.getAttribute("data-tab")); if (pn) pn.hidden = true; });
      b.classList.add("on"); b.setAttribute("aria-selected", "true");
      var p = document.getElementById("tab-" + b.getAttribute("data-tab")); if (p) { p.hidden = false; if (!reduce) { p.classList.remove("flipin"); void p.offsetWidth; p.classList.add("flipin"); } }
    });
  });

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
    { t: "ing-tail", fix: "delete, or make a separate evidenced sentence", re: [ /(,|\s[—–])\s+(highlighting|underscoring|emphasizing|emphasising|showcasing|reflecting|demonstrating|illustrating|signaling|signalling|reinforcing|cementing)\b/gi ] },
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

    $("#scanScore .big").textContent = text.trim() ? String(real.length) : "–";
    var pill = $("#scanRating");
    pill.textContent = rating;
    pill.className = "pill " + (rating === "HEAVY" ? "red" : rating === "LIGHT" ? "amber" : "");

    // chips
    var counts = {};
    spans.forEach(function (s) { counts[s.t] = (counts[s.t] || 0) + 1; });
    var chips = $("#scanChips"); chips.textContent = "";
    Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; }).forEach(function (k) {
      var c = document.createElement("span"); c.className = "chip"; c.textContent = k + ": " + counts[k]; chips.appendChild(c);
    });
    var rh = rhythm(text);
    if (rh) {
      var c2 = document.createElement("span"); c2.className = "chip";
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
      var f = document.createElement("span"); f.className = "hfix"; f.textContent = "→ " + s.fix;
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
