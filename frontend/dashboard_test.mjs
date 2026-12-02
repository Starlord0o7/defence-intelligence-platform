/* Validation-only: automated dashboard verification + screenshots. */
import puppeteer from "puppeteer-core";
import fs from "fs";

const URL = "http://localhost:5174/";
const SHOT_DIR = "../docs/screenshots";
fs.mkdirSync(SHOT_DIR, { recursive: true });

const browser = await puppeteer.launch({
  executablePath: "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  headless: "new",
  args: ["--window-size=1600,1000"],
  defaultViewport: { width: 1600, height: 1000 },
});
const page = await browser.newPage();
const apiCalls = [];
page.on("response", (res) => {
  const u = res.url();
  if (u.includes("/ucdp/")) apiCalls.push(`${res.status()} ${u.replace("http://127.0.0.1:8000", "")}`);
});

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

console.log("1. Loading app:", URL);
await page.goto(URL, { waitUntil: "networkidle2", timeout: 60000 });
await sleep(2000);
await page.screenshot({ path: `${SHOT_DIR}/01_overview.png` });
console.log("   title:", await page.title());

console.log("2. Opening UCDP India Events view");
await page.evaluate(() => {
  const btn = [...document.querySelectorAll(".nav-item")].find((b) => b.textContent.includes("UCDP"));
  btn.click();
});
await sleep(6000); // let events load + map tiles

// Stat cards
const statCards = await page.$$eval(".stats .stat-card strong", (els) => els.map((e) => e.textContent));
console.log("   stat cards:", statCards);

// Map markers rendered?
const markers = await page.$$eval(".leaflet-interactive", (els) => els.length);
console.log("   leaflet svg paths (markers):", markers);
const mapExists = await page.$(".leaflet-container") !== null;
console.log("   map container present:", mapExists);
await page.screenshot({ path: `${SHOT_DIR}/02_ucdp_dashboard_map.png` });

// Event table
const tableRows = await page.$$eval(".event-table tbody tr", (els) => els.length);
const firstRow = await page.$eval(".event-table tbody tr", (el) => el.textContent.replace(/\s+/g, " ").trim()).catch(() => "n/a");
console.log("   event table rows:", tableRows, "| first row:", firstRow);

// Matching-records counter
const countBadge = await page.$eval(".report-count", (el) => el.textContent).catch(() => "n/a");
console.log("   matching records badge:", countBadge);

console.log("3. Applying state filter (Assam)");
await page.select(".ucdp-filters label:nth-of-type(1) select", "Assam state");
await sleep(5000);
const badgeAssam = await page.$$eval(".report-count", (els) => els.map((e) => e.textContent));
console.log("   badges after Assam filter:", badgeAssam);
await page.screenshot({ path: `${SHOT_DIR}/03_filter_assama_state.png` });

console.log("4. Adding year filter 2000");
await page.select(".ucdp-filters label:nth-of-type(3) select", "2000");
await sleep(5000);
const badgeAssam2000 = await page.$$eval(".report-count", (els) => els.map((e) => e.textContent));
console.log("   badges after +year 2000:", badgeAssam2000);
await page.screenshot({ path: `${SHOT_DIR}/04_filter_assam_2000.png` });

console.log("5. Adding category filter (State-based conflict)");
await page.select(".ucdp-filters label:nth-of-type(2) select", "State-based conflict");
await sleep(5000);
const badgeAll = await page.$$eval(".report-count", (els) => els.map((e) => e.textContent));
console.log("   badges after +category:", badgeAll);
const rowsNow = await page.$$eval(".event-table tbody tr", (els) => els.length);
console.log("   table rows now:", rowsNow);
await page.screenshot({ path: `${SHOT_DIR}/05_filter_assam_2000_category.png` });

console.log("6. Search filter");
// reset filters
await page.select(".ucdp-filters label:nth-of-type(1) select", "");
await page.select(".ucdp-filters label:nth-of-type(2) select", "");
await page.select(".ucdp-filters label:nth-of-type(3) select", "");
await page.type(".ucdp-filters .filter-search input", "naxal", { delay: 30 });
await sleep(5000);
const badgeSearch = await page.$$eval(".report-count", (els) => els.map((e) => e.textContent));
console.log("   badges after search 'naxal':", badgeSearch);
await page.screenshot({ path: `${SHOT_DIR}/06_search_naxal.png` });

// reset search
await page.click(".ucdp-filters .filter-search input");
await page.evaluate(() => {
  const inp = document.querySelector(".ucdp-filters .filter-search input");
  inp.value = "";
  inp.dispatchEvent(new Event("input", { bubbles: true }));
});
await sleep(5000);

// Charts present?
const yearBars = await page.$$eval(".year-chart .year-bar-wrap", (els) => els.length);
const stateBars = await page.$$eval(".state-bars .state-bar-row", (els) => els.length);
console.log("7. year chart bars:", yearBars, "| top-region bars:", stateBars);

// scroll to charts and shoot
await page.evaluate(() => window.scrollBy(0, 900));
await sleep(1500);
await page.screenshot({ path: `${SHOT_DIR}/07_charts.png` });
await page.evaluate(() => window.scrollBy(0, 700));
await sleep(1500);
await page.screenshot({ path: `${SHOT_DIR}/08_events_table.png` });

console.log("\nAPI calls observed during session:");
[...new Set(apiCalls)].forEach((c) => console.log("  ", c));

await browser.close();
console.log("\nDONE");
