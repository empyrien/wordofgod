(() => {
  "use strict";

  const QUERY_BINS = 19;
  const ANSWER_BINS = 11;
  // Python's isalpha() and "ARABIC" in name() after NFKC, using Unicode 13.
  const ARABIC_LETTER = /[\u{620}-\u{64A}\u{66E}-\u{66F}\u{671}-\u{6D3}\u{6D5}\u{6E5}-\u{6E6}\u{6EE}-\u{6EF}\u{6FA}-\u{6FC}\u{6FF}\u{750}-\u{77F}\u{8A0}-\u{8B4}\u{8B6}-\u{8C7}\u{FB50}-\u{FBB1}\u{FBD3}-\u{FD3D}\u{FD50}-\u{FD8F}\u{FD92}-\u{FDC7}\u{FDF0}-\u{FDFB}\u{FE70}-\u{FE74}\u{FE76}-\u{FEFC}\u{1EE00}-\u{1EE03}\u{1EE05}-\u{1EE1F}\u{1EE21}-\u{1EE22}\u{1EE24}\u{1EE27}\u{1EE29}-\u{1EE32}\u{1EE34}-\u{1EE37}\u{1EE39}\u{1EE3B}\u{1EE42}\u{1EE47}\u{1EE49}\u{1EE4B}\u{1EE4D}-\u{1EE4F}\u{1EE51}-\u{1EE52}\u{1EE54}\u{1EE57}\u{1EE59}\u{1EE5B}\u{1EE5D}\u{1EE5F}\u{1EE61}-\u{1EE62}\u{1EE64}\u{1EE67}-\u{1EE6A}\u{1EE6C}-\u{1EE72}\u{1EE74}-\u{1EE77}\u{1EE79}-\u{1EE7C}\u{1EE7E}\u{1EE80}-\u{1EE89}\u{1EE8B}-\u{1EE9B}\u{1EEA1}-\u{1EEA3}\u{1EEA5}-\u{1EEA9}\u{1EEAB}-\u{1EEBB}]/u;
  const IGNORED = /[\p{Mark}ـ\u200c\u200d]/u;

  function normalize(text, fold) {
    const chars = [];
    for (const original of text.normalize("NFKC")) {
      const replacement = fold[original];
      const char = typeof replacement === "number" ? String.fromCodePoint(replacement) : replacement ?? original;
      if (!IGNORED.test(char)) {
        chars.push(ARABIC_LETTER.test(char) ? char : " ");
      }
    }
    return chars.join("").trim().replace(/ +/g, " ");
  }

  function wordValue(word, letterValues) {
    let total = 0;
    for (const char of word) {
      const value = letterValues[char];
      if (!Number.isSafeInteger(value) || value <= 0) return null;
      total += value;
    }
    return total;
  }

  function lookUpName(text, table, letterValues, fold) {
    const word = normalize(text, fold);
    if (!word || word.includes(" ")) return { error: "Enter one word in Arabic or Persian." };

    const total = wordValue(word, letterValues);
    if (total === null) return { error: "The word contains a letter with no supported abjad value." };

    const matches = [];
    table.forEach((row, rowIndex) => {
      row.forEach((value, columnIndex) => {
        if (value === total) matches.push({ row: rowIndex + 1, column: columnIndex + 1 });
      });
    });
    return { total, matches };
  }

  function queryHistogram(text, letterValues, fold) {
    const normalized = normalize(text, fold);
    const counts = Array(QUERY_BINS).fill(0);
    let mapped = 0;
    let dropped = 0;
    for (const word of normalized ? normalized.split(" ") : []) {
      const value = wordValue(word, letterValues);
      if (value === null) {
        dropped++;
        continue;
      }
      counts[(value - 1) % QUERY_BINS]++;
      mapped++;
    }
    return { counts, mapped, dropped };
  }

  function compareScores(first, second) {
    return second.numerator * first.length - first.numerator * second.length;
  }

  function scoreQuery(text, matrix, answers, letterValues, fold) {
    const { counts, mapped, dropped } = queryHistogram(text, letterValues, fold);
    if (!mapped) return { mapped, dropped, results: [] };

    const weighted = Array(ANSWER_BINS).fill(0);
    matrix.forEach((row, i) => {
      row.forEach((value, j) => { weighted[j] += value * counts[i]; });
    });

    const ranked = answers.map(({ id, anchor, bins }) => {
      const length = bins.reduce((sum, count) => sum + count, 0);
      const numerator = bins.reduce((sum, count, i) => sum + count * weighted[i], 0);
      return { id, anchor, numerator, length, score: numerator / length };
    }).sort((first, second) => compareScores(first, second) || first.id - second.id);

    let first = 0;
    while (first < ranked.length) {
      let end = first + 1;
      while (end < ranked.length && compareScores(ranked[first], ranked[end]) === 0) end++;
      for (let i = first; i < end; i++) {
        ranked[i].rank = first + 1;
        ranked[i].tieCount = end - first;
      }
      first = end;
    }
    return { mapped, dropped, results: ranked };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { normalize, queryHistogram, scoreQuery, lookUpName };
  }
  if (typeof window === "undefined") return;
  window.abjadQuery = { normalize, queryHistogram, scoreQuery, lookUpName };

  const form = document.querySelector("#query-form");
  if (!form) return;
  const query = document.querySelector("#query-text");
  const choice = document.querySelector("#query-matrix");
  const button = document.querySelector("#query-submit");
  const status = document.querySelector("#query-status");
  const results = document.querySelector("#query-results");
  const links = document.querySelector("#query-links");
  const nameForm = document.querySelector("#name-lookup-form");
  const nameInput = document.querySelector("#name-lookup-text");
  const nameButton = document.querySelector("#name-lookup-submit");
  const nameStatus = document.querySelector("#name-lookup-status");

  function validRows(matrix, length, width) {
    return Array.isArray(matrix) && matrix.length === length && matrix.every(
      row => Array.isArray(row) && row.length === width &&
        row.every(value => Number.isSafeInteger(value) && value >= 0)
    );
  }

  async function loadModel() {
    status.textContent = "Loading experiment data…";
    try {
      const response = await fetch("./model.json");
      if (!response.ok) throw new Error("Missing experiment data");
      const model = await response.json();
      const section = new URL(model.section_url);
      if (section.origin !== "https://www.bahai.org" ||
          !validRows(model.matrices?.table, QUERY_BINS, ANSWER_BINS) ||
          !validRows(model.matrices?.prayer, QUERY_BINS, ANSWER_BINS) ||
          !model.letter_values || !model.fold ||
          !Array.isArray(model.answers) || !model.answers.length ||
          !model.answers.every(({ id, anchor, bins }) =>
            Number.isSafeInteger(id) && id > 0 && /^[0-9]+$/.test(anchor) &&
            validRows([bins], 1, ANSWER_BINS) && bins.some(Boolean))) {
        throw new Error("Invalid experiment data");
      }
      button.disabled = false;
      nameButton.disabled = false;
      status.textContent = "";
      nameForm.addEventListener("submit", event => {
        event.preventDefault();
        const { error, total, matches } = lookUpName(
          nameInput.value, model.matrices.table, model.letter_values, model.fold
        );
        if (error) {
          nameStatus.textContent = error;
          nameInput.focus();
          return;
        }
        const locations = matches.map(({ row, column }) => `row ${row} column ${column}`);
        nameStatus.textContent = `Abjad total ${total}. ` + (
          locations.length ? `Found at ${locations.join(", ")}.` : "No printed cell with that value."
        );
      });
      form.addEventListener("submit", event => {
        event.preventDefault();
        results.hidden = true;
        links.replaceChildren();

        const matrix = model.matrices[choice.value];
        const ranked = scoreQuery(query.value, matrix, model.answers, model.letter_values, model.fold);
        if (!ranked.mapped) {
          status.textContent = ranked.dropped
            ? "The Arabic or Persian words entered have no supported letter values."
            : "Enter a word in Arabic or Persian.";
          query.focus();
          return;
        }

        const displayed = ranked.results.slice(0, 3);
        for (const item of displayed) {
          const li = document.createElement("li");
          const link = document.createElement("a");
          const url = new URL(section);
          url.hash = item.anchor;
          link.href = url.href;
          link.textContent = `Answer ${item.id}`;
          li.append(link);
          if (item.tieCount > 1) {
            li.append(` — tied at rank ${item.rank} with ${item.tieCount - 1} other answer${item.tieCount === 2 ? "" : "s"}`);
          }
          links.append(li);
        }
        results.hidden = false;
        const ignored = ranked.dropped
          ? ` Skipped ${ranked.dropped} word${ranked.dropped === 1 ? "" : "s"} with unsupported letters.`
          : "";
        status.textContent = `Showing ${displayed.length} of ${ranked.results.length} ranked answers.${ignored}`;
      });
    } catch {
      status.textContent = "The experiment data could not load. Reload the page to try again.";
      nameStatus.textContent = status.textContent;
    }
  }

  loadModel();
})();
