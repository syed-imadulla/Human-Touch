// Runs the website scanner (docs/assets/app.js) in Node on a JSON list of texts; prints counted totals. Used by test_v21.py.
const fs=require('fs'); const vm=require('vm');
const rules=fs.readFileSync('docs/assets/rules.js','utf8'); const app=fs.readFileSync('docs/assets/app.js','utf8');
const src=app.slice(app.indexOf('  /* ---------------- scanner'), app.indexOf('  function rhythm('));
const ctx={window:{}}; vm.createContext(ctx); vm.runInContext(rules,ctx);
vm.runInContext('var HT_SCAN=(function(){'+src+' return scan;})();', ctx);
const texts=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const out=texts.map(t=>ctx.HT_SCAN(t).filter(s=>s.status==='counted').length);
console.log(JSON.stringify(out));
