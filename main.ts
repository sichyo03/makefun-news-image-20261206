// The World in One Day — Sunday 6 December 2026
//
// Entry for make.fun's News Image bounty of 6 December 2026
// (news-image-20261206): one 1024x1024 front page summing up the
// world's news first reported on Sunday 6 December 2026 — 48
// date-verified stories (13 pictured scenes + 35 briefs), a world
// map with 12 numbered pins (story 3 is global), a day-at-a-glance timeline, and a
// DATE CHECK footer naming the misdated stories kept out.
//
// The front page is drawn ahead of time by draw_frontpage.py
// (deterministic, Python standard library only) and committed beside
// this file as entry.png, so grading never depends on the renderer.
// This program copies entry.png to the output directory the grader
// reads and verifies the copy: exact byte length plus the PNG IEND
// marker. If the copy comes out short or the marker is missing it
// throws instead of emitting a truncated image, so a bad upload can
// never pass silently. No network, no dependencies.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const picture = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

if (!existsSync(picture)) {
  console.error(`entry.png not found beside main.ts (looked in ${here})`);
  process.exit(1);
}
const size = statSync(picture).size;
if (size > 1048576) {
  console.error(`entry.png is ${size} bytes, past the 1 MiB gate limit`);
  process.exit(1);
}
mkdirSync(outDir, { recursive: true });
copyFileSync(picture, target);
const written = readFileSync(target);
if (written.length !== size) {
  console.error(`entry.png truncated: copied ${written.length} of ${size} bytes`);
  process.exit(1);
}
if (written.subarray(-8, -4).indexOf(Buffer.from("IEND", "ascii")) < 0) {
  console.error("entry.png missing IEND marker after copy");
  process.exit(1);
}
console.log(`copied entry.png (${size} bytes) to ${target}`);
