// Let the existing pagination/page-fit checks use the installed Playwright runtime.
// CI supplies SRR_PLAYWRIGHT_MODULE; developers can also install playwright normally.
const Module = require('module');
const originalLoad = Module._load;
let playwright;
for (const candidate of [process.env.SRR_PLAYWRIGHT_MODULE, 'playwright', '/opt/node-tools/node_modules/playwright'].filter(Boolean)) {
  try { playwright = originalLoad.call(Module, candidate, module, false); break; } catch (error) {
    if (error.code !== 'MODULE_NOT_FOUND') throw error;
  }
}
if (!playwright) throw new Error('Install Playwright or set SRR_PLAYWRIGHT_MODULE before running browser checks.');
if (process.env.SRR_BROWSER_PATH) {
  const launch = playwright.chromium.launch.bind(playwright.chromium);
  playwright.chromium.launch = options => launch({ ...options, executablePath: process.env.SRR_BROWSER_PATH });
}
Module._load = function (request, parent, isMain) {
  if (request === 'playwright' || request === '/opt/node-tools/node_modules/playwright') return playwright;
  return originalLoad.call(this, request, parent, isMain);
};
