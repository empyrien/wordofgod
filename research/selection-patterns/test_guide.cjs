// Run locally with Node. This exercises the inline script without a browser or network access.
// Layout and native keyboard behavior require a separate browser check.
"use strict";
const fs = require("fs"),
  assert = require("assert");
if (!process.argv[2]) throw Error("Pass a generated guide as the first argument");
const source = fs.readFileSync(process.argv[2], "utf8");
const full = !process.argv.includes("--partial");
const nodes = {};
class Element {
  children = [];
  attrs = {};
  hidden = false;
  value = "";
  textContent = "";
  append(...a) {
    for (const e of a) this.children.push(e);
  }
  setAttribute(k, v) {
    this.attrs[k] = v;
  }
  replaceChildren(...a) {
    this.children = a;
  }
  focus() {}
}
for (let m of source.matchAll(/ id="([^"]+)"/g)) {
  assert(!nodes[m[1]]);
  nodes[m[1]] = new Element();
}
const script = source.split("<script>")[1].split("</script>")[0];
nodes.archive.textContent = source.split('id="archive">')[1].split("</script>")[0];
global.document = { getElementById: (id) => nodes[id], createElement: (x) => new Element() };
let state = Function("document", script + ";return {data,view,birds}")(global.document);
const l = (id) => nodes[id];
const allText = (el) => el.textContent + el.children.map(allText).join("");
assert(l("item").value === "T23-1");
assert(l("variant").children.length === 21);
for (let i = 0; i < 21; i++) {
  l("variant").value = String(i);
  l("variant").onchange();
  assert(l("example").children.length === (i < 3 ? 38 : 59));
  assert(allText(l("ordergrade")).includes("3"));
}
for (const i of [27, 28, 29, 18, 21])
  for (let length of ["short", "long"]) {
    l("transferline").value = String(i);
    l("transfersize").value = length;
    l("transferline").onchange();
    assert(allText(l("reference")).split(/\s+/).length === (length === "short" ? 38 : 59));
    assert(allText(l("selection")).split(/\s+/).length === (length === "short" ? 38 : 59));
    assert(allText(l("proscore")).match(/3\/3.*3\/3/));
    assert.equal(Boolean(allText(l("selscore")).match(/3\/3.*3\/3/)), i === 27 && length === "short");
  }
assert.equal(allText(l("broken")), "نزاع بود");
l("arabic").onclick();
assert(l("seven").hidden);
assert(l("item").value === "T01-2");
assert(l("site").children.length === 4);
let p = 0,
  s = 0,
  r = 0;
for (let group of ["opening", "five", "rearranged"]) {
  l("group").value = group;
  l("group").onchange();
  let options = l("item").children;
  assert.equal(options.length, state.data.stories.filter((a) => a.group === group).length);
  for (let o of options) {
    l("item").value = o.value;
    l("item").onchange();
    p++;
    let story = state.data.stories.find((r) => r.item === o.value);
    for (let k = 0; k < l("actions").children.length; k++) {
      l("actions").children[k].onclick();
      r++;
      const name = l("actions").children[k].textContent;
      const cur = story.rows.find(
        (t) =>
          t.mode ===
          { Opening: "opening", "3 more": "short", "6 more": "long", "Other order": "other" }[name],
      );
      let positions = [],
        n = 0;
      for (let [skip, take] of cur.steps) {
        n += skip;
        for (let j = 0; j < take; j++) positions.push(++n);
      }
      assert.equal(
        allText(l("passage")).trim(),
        positions.map((x) => state.data.library[story.book].words[x - 1]).join(" "),
      );
      if (full) assert(cur.grade);
      if (cur.grade) assert(l("readingid").textContent.includes(cur.grade[2]));
      assert.equal(!l("pairproof").hidden, group === "opening");
      if (group === "opening") {
        const info = state.data.opportunities[o.value + (cur.mode === "other" ? "-alt" : "")];
        assert(info);
        assert.equal(!l("pairlink").hidden, !!info.forced);
        if (info.forced) assert(l("pairlink").href.includes(info.pin));
        assert(allText(l("chancefact")).length > 50);
      }
      assert.equal(l("site").children.length, cur.addresses.length);
      assert.equal(l("math").children.length, cur.steps.length);
      assert.equal(l("where").hidden, !cur.addresses.length);
      cur.addresses.forEach((site, idx) => {
        l("site").value = String(idx);
        l("site").onchange();
        s++;
        assert(l("source").href.includes(site[0]));
        assert.equal(l("math").children[0].children[0].textContent, site[3][0][0]);
        assert.equal(site[3].length, cur.steps.length);
        for (let j = 0; j < cur.steps.length; j++)
          assert.equal(1 + ((site[3][j][1] - 1) % 9), cur.steps[j][0]);
      });
    }
  }
}
l("flight").onclick();
assert(l("two").hidden);
assert(!l("one").hidden);
for (let [k, n] of [35, 49, 65].entries()) {
  l("extent").children[k].onclick();
  assert.equal(l("passage").children.length, n);
  if (full) assert(!allText(l("verdict")).includes("pending"));
}
l("book").onclick();
assert(!l("two").hidden);
assert(l("one").hidden);
console.log({ cases: p, panels: r, sourceChecks: s, birdLengths: 3, complete: full });
let count = 0;
for (const key of Object.keys(state.data.folds)) {
  for (const mode of Object.keys(state.data.folds[key].modes)) {
    l("folditem").value = key;
    l("foldmode").value = mode;
    l("foldmode").onchange();
    count++;
    const section = state.data.folds[key].modes[mode];
    assert.equal(l("foldtext").textContent, section.foldshort.words.join(" "));
    assert.equal(l("foldextend").hidden, !section.foldlong);
    if (full) {
      assert(section.foldshort.grade);
      if (section.foldlong) assert(section.foldlong.grade);
    }
  }
}
console.log(count, "fold displays OK");

l("flight").onclick();
assert(l("place").value === "BH00084");
assert(l("cut").value === "7");
assert(allText(l("localized")).includes("فی السّموات و الأرض و"));
assert(allText(l("shifted")).includes("من یستبشر به"));
let places = 0,
  dual = 0;
for (const k of Object.keys(state.data.placement)) {
  l("place").value = k;
  l("place").onchange();
  const info = state.data.placement[k];
  assert.equal(Number(l("cut").value), info.cases.find((c) => c.chosen).start);
  for (const entry of info.cases) {
    l("cut").value = String(entry.start);
    l("cut").onchange();
    const diff = info.words.filter((w, j) => j < entry.pos || j >= entry.pos + entry.width);
    assert.equal(allText(l("shiftedall")), diff.join(" "));
    assert.equal(allText(l("localized")).trim().split(/\s+/).length, 19);
    assert.equal(allText(l("shifted")).trim().split(/\s+/).length, 19 - entry.width);
    assert(allText(l("cutdescription")).length > 12);
    assert.equal(entry.passed, Number(entry.grades.every((x) => x === 3)));
    dual += entry.passed;
    places++;
  }
}
assert.equal(places, 32);
assert.equal(dual, 9);
l("book").onclick();
l("jac").onclick();
assert(!l("jacob").hidden);
assert(l("item").value === "R05-03");
assert.equal(Number(l("jacsize").value), 8);
let n = 0;
for (const length of [5, 8, 11])
  for (const how of ["main", "prose"]) {
    l("jacsize").value = String(length);
    l("comparejac").value = how;
    l("comparejac").onchange();
    for (let x of ["inv", "brl"]) {
      const t = allText(l(x)).trim().split(/\s+/);
      assert.equal(t.length, { 5: 24, 8: 42, 11: 54 }[length]);
      if (how === "main") assert.equal(t.includes("فلم"), x === "inv");
      if (full) assert(allText(l(x + "scores")).match(/\d\/3.*\d\/3/));
      n++;
    }
  }
assert.equal(n, 12);
if (full) assert.equal(Object.keys(state.data.repeated).length, 208);
l("actions").children[0].onclick();
if (full) assert(!l("repeat").hidden);
l("flight").onclick();
assert(l("repeat").hidden);
l("book").onclick();
l("persian").onclick();
assert(l("jacob").hidden);
assert(l("repeat").hidden);
assert(!l("seven").hidden);
console.log({
  placements: places,
  agree: dual,
  parallelArabic: n,
  repeated: Object.keys(state.data.repeated).length,
});
