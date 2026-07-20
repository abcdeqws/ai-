/**
 * Capture home + login screenshots at 2560x1440 for layout/brand verification.
 */
import { chromium } from '@playwright/test';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.resolve(__dirname, '../../assets/preview');

async function main() {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 2560, height: 1440 } });

  await page.goto('http://127.0.0.1:8000/', { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForTimeout(1500);
  const homePath = path.join(outDir, 'home_2560x1440.png');
  await page.screenshot({ path: homePath, fullPage: false });

  // Measure layout slots
  const metrics = await page.evaluate(() => {
    const shell = document.querySelector('body');
    const aside = document.querySelector('aside');
    const main = document.querySelector('main');
    const scroll = document.querySelector('[data-testid="home-dashboard-scroll"]');
    const rect = (el: Element | null) => {
      if (!el) return null;
      const r = (el as HTMLElement).getBoundingClientRect();
      return { w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y) };
    };
    return {
      viewport: { w: window.innerWidth, h: window.innerHeight },
      bodyScroll: { x: document.documentElement.scrollWidth > window.innerWidth, y: document.documentElement.scrollHeight > window.innerHeight },
      aside: rect(aside),
      main: rect(main),
      reportScroll: scroll
        ? {
            overflowY: getComputedStyle(scroll as HTMLElement).overflowY,
            overflowX: getComputedStyle(scroll as HTMLElement).overflowX,
            ...rect(scroll),
          }
        : null,
      title: document.title,
      brandText: Array.from(document.querySelectorAll('p,h1,h2,h3,span'))
        .map((el) => el.textContent || '')
        .filter((t) => t.includes('如意金股') || t.includes('RuyiDailyStockAnalysis'))
        .slice(0, 8),
    };
  });

  await page.goto('http://127.0.0.1:8000/login', { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForTimeout(1000);
  const loginPath = path.join(outDir, 'login_2560x1440.png');
  await page.screenshot({ path: loginPath, fullPage: false });

  const fs = await import('node:fs');
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, 'layout_metrics.json'), JSON.stringify({ homePath, loginPath, metrics }, null, 2), 'utf-8');
  console.log(JSON.stringify({ homePath, loginPath, metrics }, null, 2));
  await browser.close();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
