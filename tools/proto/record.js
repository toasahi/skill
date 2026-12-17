// Usage: node record.js OUT_DIR  (needs playwright and ffmpeg)
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
(async () => {
	const out = path.resolve(process.argv[2]);
	const browser = await chromium.launch();
	const page = await browser.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
	await page.goto('file://' + path.join(__dirname, 'lanes.html'));
	for (const [scene, T] of [['dive', 1.8], ['anchor', 1.85]]) {
		const dir = fs.mkdtempSync(path.join(require('os').tmpdir(), scene));
		const fps = 30, frames = Math.round((T + 0.6) * fps);
		for (let i = 0; i < frames; i++) {
			await page.evaluate(([s, t]) => window.render(s, t), [scene, i / fps]);
			await page.screenshot({ path: `${dir}/f${String(i).padStart(4, '0')}.png` });
		}
		execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', `${dir}/f%04d.png`, '-pix_fmt', 'yuv420p', `${out}/lanes-${scene}.mp4`]);
		const pick = [0, 0.2, 0.4, 0.6, 0.8, 1.0].map((p) => Math.round(p * T * fps));
		execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...pick.flatMap((n) => ['-i', `${dir}/f${String(n).padStart(4, '0')}.png`]),
			'-filter_complex', `${pick.map((_, i) => `[${i}:v]scale=480:270[v${i}]`).join(';')};${pick.map((_, i) => `[v${i}]`).join('')}xstack=inputs=6:layout=0_0|480_0|960_0|0_270|480_270|960_270`,
			`${out}/lanes-${scene}-strip.png`]);
	}
	await browser.close();
})();
