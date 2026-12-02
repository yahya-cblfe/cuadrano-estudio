// Playwright helper: system Chromium + SwiftShader (software WebGL), so QA never loads the shared GPU.
import { chromium } from '/home/yss/Documents/ai-jobs/demos-20261201/record/node_modules/playwright-core/index.mjs';
export const BASE = process.env.BASE || 'http://127.0.0.1:8830';
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export const launch = () => chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
