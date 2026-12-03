// news-image-20261203 v2 entry: the poster is entry.png beside this file
// (drawn by draw_poster.py); this program copies it to the output
// directory as entry.png and warns on stderr if the picture is outside
// the gate's limits (whole PNG, at most 1 MiB, at most 1024 by 1024).
// Run locally:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const src = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(src, join(outDir, 'entry.png'));

const bytes = readFileSync(src);
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;
if (bytes.length > MAX_BYTES) {
  console.error(`entry.png is ${bytes.length} bytes, over the ${MAX_BYTES}-byte cap`);
}
const isPng = bytes.length > 24 && bytes[0] === 0x89 && bytes[1] === 0x50
  && bytes[2] === 0x4e && bytes[3] === 0x47;
if (isPng) {
  const w = bytes.readUInt32BE(16);
  const h = bytes.readUInt32BE(20);
  if (w !== 1024 || h !== 1024) {
    console.error(`entry.png is ${w}x${h}, expected 1024x1024`);
  }
  if (w > MAX_SIDE || h > MAX_SIDE) {
    console.error(`entry.png is ${w}x${h}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  }
} else {
  console.error('entry.png does not start with the PNG signature');
}
