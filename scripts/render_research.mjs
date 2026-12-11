import fs from 'node:fs';
import path from 'node:path/posix';
import { marked } from './vendor/marked-17.0.5.mjs';

// Render only the reviewed research files. This converter accepts HTTPS source
// citations and the known study files. Raw HTML and external images are rejected.
const { pages, files } = JSON.parse(fs.readFileSync(0, 'utf8'));
const allowed = new Set(files);
const pageTargets = new Map(pages.map(page => [page.source, page.target]));

function destination(source, target, reference, isImage) {
  if (reference.startsWith('https://')) {
    const url = new URL(reference);
    if (isImage || url.username || url.password) throw new Error('Invalid external citation');
    // Keep query separators intact in HTML readers that parse &paragraph as ¶graph.
    return url.search ? reference.replace(/&(?!amp;)/g, '&amp;') : reference;
  }
  if (!reference || reference.startsWith('/') || /[:\\#?]/.test(reference)) {
    throw new Error(`Unsupported local reference ${reference}`);
  }
  const local = path.normalize(path.join(path.dirname(source), reference));
  if (!allowed.has(local)) throw new Error(`Unknown reference ${source}: ${reference}`);
  if (pageTargets.has(local)) {
    const directory = path.dirname(pageTargets.get(local));
    return (path.relative(path.dirname(target), directory) || '.') + '/';
  }
  let out = path.join('research', local);
  if (local === 'geometry/circle-and-grid.png') out = 'assets/circle-and-grid.png';
  return path.relative(path.dirname(target), out);
}

const rendered = [];
for (const page of pages) {
  const html = marked.parse(page.text, {
    gfm: true,
    walkTokens(token) {
      if (token.type === 'html') throw new Error(`Raw HTML is disabled in ${page.source}`);
      if (token.type === 'link' || token.type === 'image') {
        token.href = destination(page.source, page.target, token.href, token.type === 'image');
      }
    },
  });
  rendered.push(html);
}
process.stdout.write(JSON.stringify(rendered));
