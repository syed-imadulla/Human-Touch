/* Human Touch site: vanilla JS, no dependencies, no network calls. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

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
      var f = document.createElement("span"); f.className = "fix"; f.textContent = "→ " + s.fix;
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

  /* ---------------- tabs ---------------- */
  function tabs(sel, attr, prefix) {
    var btns = $$(sel);
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        btns.forEach(function (x) { x.classList.remove("on"); x.setAttribute("aria-selected", "false"); var pn = document.getElementById(prefix(x.getAttribute(attr))); if (pn) pn.hidden = true; });
        b.classList.add("on"); b.setAttribute("aria-selected", "true");
        var panel = document.getElementById(prefix(b.getAttribute(attr))); if (panel) panel.hidden = false;
      });
    });
  }
  tabs(".tabs button", "data-tab", function (k) { return "tab-" + k; });
  tabs(".ba-tabs button", "data-ba", function (k) { return k === "before" ? "baBefore" : "baAfter"; });

  /* ---------------- copy buttons ---------------- */
  $$(".copy").forEach(function (b) {
    b.addEventListener("click", function () {
      var txt = b.getAttribute("data-copy");
      var done = function () { b.textContent = "copied"; setTimeout(function () { b.textContent = "copy"; }, 1400); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(done, done);
      else done();
    });
  });

  /* ---------------- hero edit animation ---------------- */
  var hero = $("#heroEdit");
  if (hero && !(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches)) {
    setInterval(function () { hero.classList.toggle("play"); }, 2200);
  }
})();
