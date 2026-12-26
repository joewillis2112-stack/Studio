// The browser the checks and screenshots use, wherever this runs.
import fs from 'node:fs';
export { chromium } from 'playwright-core';
const cloud = '/opt/pw-browsers/chromium'; // already there in a Claude cloud container; elsewhere: npx playwright-core install chromium
export const CHROME = fs.existsSync(cloud) ? cloud : undefined;
// The container's Chromium is a wrapper that drops --use-angle=swiftshader unless told to keep it; without it, part of a WebGL canvas stays blank. Harmless elsewhere.
export const GL_ENV = { ...process.env, CHROMIUM_KEEP_GL_SWITCHES: '1' };
