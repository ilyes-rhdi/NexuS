const fs = require("fs");
const path = require("path");
const { chromium } = require(path.resolve(__dirname, "playwright-run/node_modules/playwright"));

const BASE_URL = "http://localhost:3000";
const API_PREFIX = "http://localhost:8080/";

function now() {
  return new Date().toISOString();
}

function routeRecord(route) {
  return {
    route,
    visitedUrl: "",
    status: "unknown",
    checks: [],
    errors: [],
    consoleErrors: [],
    pageErrors: [],
    apiCalls: [],
  };
}

async function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function clickAndWait(page, locator, waitForUrl) {
  await Promise.all([
    page.waitForURL(waitForUrl, { timeout: 20000 }),
    locator.click(),
  ]);
}

async function captureErrors(page, record) {
  const bannerErrors = await page.locator(".banner--error").allTextContents();
  for (const text of bannerErrors) {
    const normalized = text.trim();
    if (normalized && !record.errors.includes(normalized)) {
      record.errors.push(normalized);
    }
  }
}

async function ensureNoRuntimeErrors(record) {
  if (record.consoleErrors.length || record.pageErrors.length) {
    record.status = record.status === "broken" ? "broken" : "partial";
  }
  if (record.errors.length) {
    record.status = record.status === "broken" ? "broken" : "partial";
  }
}

async function recordRoute(record, page, checkFn) {
  const consoleStart = globalThis.__consoleMessages.length;
  const pageErrorStart = globalThis.__pageExceptions.length;
  const apiCallStart = globalThis.__apiCalls.length;
  try {
    await checkFn();
    record.visitedUrl = page.url();
    if (record.status === "unknown") {
      record.status = record.errors.length || record.consoleErrors.length || record.pageErrors.length ? "partial" : "working";
    }
  } catch (error) {
    record.status = "broken";
    record.errors.push(error instanceof Error ? error.message : String(error));
  }
  await captureErrors(page, record);
  record.consoleErrors = globalThis.__consoleMessages.slice(consoleStart);
  record.pageErrors = globalThis.__pageExceptions.slice(pageErrorStart);
  record.apiCalls = globalThis.__apiCalls.slice(apiCallStart);
  await ensureNoRuntimeErrors(record);
  return record;
}

async function main() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext();
  const page = await context.newPage();

  const apiCalls = [];
  const consoleMessages = [];
  const pageExceptions = [];

  globalThis.__apiCalls = apiCalls;
  globalThis.__consoleMessages = consoleMessages;
  globalThis.__pageExceptions = pageExceptions;

  page.on("console", (message) => {
    if (message.type() === "error") {
      consoleMessages.push(`[${now()}] ${message.text()}`);
    }
  });

  page.on("pageerror", (error) => {
    pageExceptions.push(`[${now()}] ${error.message}`);
  });

  page.on("response", async (response) => {
    const url = response.url();
    if (!url.startsWith(API_PREFIX)) {
      return;
    }
    let body = "";
    try {
      const text = await response.text();
      body = text.length > 600 ? `${text.slice(0, 600)}...` : text;
    } catch (error) {
      body = `<<unavailable: ${error instanceof Error ? error.message : String(error)}>>`;
    }
    apiCalls.push({
      at: now(),
      url,
      status: response.status(),
      method: response.request().method(),
      resourceType: response.request().resourceType(),
      body,
    });
  });

  page.on("requestfailed", (request) => {
    if (request.url().startsWith(API_PREFIX)) {
      apiCalls.push({
        at: now(),
        url: request.url(),
        status: "FAILED",
        method: request.method(),
        resourceType: request.resourceType(),
        body: request.failure()?.errorText || "request failed",
      });
    }
  });

  const routes = [];

  const home = routeRecord("/");
  routes.push(await recordRoute(home, page, async () => {
    await page.goto(`${BASE_URL}/`, { waitUntil: "networkidle", timeout: 30000 });
    await page.waitForURL("**/login", { timeout: 20000 });
    home.checks.push("Anonymous visit to / redirects to /login");
  }));

  const login = routeRecord("/login");
  routes.push(await recordRoute(login, page, async () => {
    await page.goto(`${BASE_URL}/login`, { waitUntil: "networkidle", timeout: 30000 });
    await page.getByRole("heading", { name: "Enter your workspace" }).waitFor({ timeout: 20000 });
    login.checks.push("Login page heading rendered");
    await page.getByLabel("Email").fill("student@nexus.local");
    await page.getByLabel("Password").fill("Passw0rd!");
    await Promise.all([
      page.waitForURL("**/dashboard", { timeout: 30000 }),
      page.getByRole("button", { name: "Open the atelier" }).click(),
    ]);
    login.checks.push("Login form submitted and redirected to /dashboard");
  }));

  const dashboard = routeRecord("/dashboard");
  routes.push(await recordRoute(dashboard, page, async () => {
    await page.waitForURL("**/dashboard", { timeout: 20000 });
    await page.getByRole("heading", { name: "Learning command center" }).waitFor({ timeout: 20000 });
    await page.getByText("Conversations").waitFor({ timeout: 20000 });
    await page.locator(".atelier-nav").getByRole("link", { name: "Chat", exact: true }).waitFor({ timeout: 10000 });
    dashboard.checks.push("Dashboard heading and metrics rendered after login");
  }));

  const chat = routeRecord("/chat");
  routes.push(await recordRoute(chat, page, async () => {
    await clickAndWait(page, page.locator(".atelier-nav").getByRole("link", { name: "Chat", exact: true }), "**/chat");
    await page.waitForLoadState("networkidle", { timeout: 20000 });
    await page.getByRole("heading", { name: "Multi-agent chat" }).waitFor({ timeout: 20000 });
    await page.getByText("Choose your current guide").waitFor({ timeout: 20000 });
    chat.checks.push("Chat route rendered via sidebar navigation");

    await page.getByLabel("Message").fill("Give me a short framework for chest pain history taking.");
    await page.getByRole("button", { name: "Send message" }).click();
    await page.locator(".message-bubble--user").last().waitFor({ timeout: 20000 });
    await page.locator(".message-bubble--assistant").last().getByText("Educational reasoning path").waitFor({
      timeout: 30000,
    });
    chat.checks.push("Chat send flow created a conversation and streamed an assistant response");
  }));

  const library = routeRecord("/library");
  routes.push(await recordRoute(library, page, async () => {
    await clickAndWait(page, page.locator(".atelier-nav").getByRole("link", { name: "Library", exact: true }), "**/library");
    await page.waitForLoadState("networkidle", { timeout: 20000 });
    await page.getByRole("heading", { name: "Library" }).waitFor({ timeout: 20000 });
    await page.getByText("Approach to Chest Pain in Clinical History Taking").waitFor({ timeout: 20000 });
    library.checks.push("Library route rendered seeded documents");

    await page.getByRole("button", { name: "Create note" }).first().click();
    await page.waitForURL("**/notes?noteId=*", { timeout: 30000 });
    library.checks.push("Create note action navigated into notes workspace");
  }));

  const notes = routeRecord("/notes");
  routes.push(await recordRoute(notes, page, async () => {
    await page.getByRole("heading", { name: "Notes workspace", exact: true }).waitFor({ timeout: 20000 });
    const editMarker = `Verification ${Date.now()}`;
    await page.getByLabel("Title").fill(`Chest pain study note ${editMarker}`);
    await page.getByLabel("Content").fill(`Initial note content for ${editMarker}.`);
    await page.getByRole("button", { name: "Save note" }).click();
    await page.getByText("Note saved successfully.").waitFor({ timeout: 20000 });
    notes.checks.push("Notes route loaded selected note and saved edits");

    await page.getByRole("button", { name: "Summarize" }).click();
    await page.getByText("Summarize completed.").waitFor({ timeout: 20000 });
    notes.checks.push("Note transform completed and updated the note");
  }));

  const simulation = routeRecord("/simulation");
  routes.push(await recordRoute(simulation, page, async () => {
    await clickAndWait(page, page.locator(".atelier-nav").getByRole("link", { name: "Simulation", exact: true }), "**/simulation");
    await page.waitForLoadState("networkidle", { timeout: 20000 });
    await page.getByRole("heading", { name: "Clinical simulation" }).waitFor({ timeout: 20000 });
    await page.getByText("Chest Pain While Climbing Stairs").waitFor({ timeout: 20000 });
    simulation.checks.push("Simulation index rendered seeded cases");

    await page.getByRole("button", { name: "Start consultation" }).first().click();
    await page.waitForURL(/\/simulation\/.+/, { timeout: 30000 });
    simulation.checks.push("Starting a case created a session and navigated to the dynamic session route");
  }));

  const simulationSession = routeRecord("/simulation/[sessionId]");
  routes.push(await recordRoute(simulationSession, page, async () => {
    await page.getByRole("heading", { name: "Live consultation" }).waitFor({ timeout: 20000 });
    await page.getByText("Synthetic educational patient").waitFor({ timeout: 20000 });
    await page.getByLabel("Your next question").fill("When did this start and does it spread anywhere?");
    await page.getByRole("button", { name: "Send question" }).click();
    await page.getByText("It started about two hours ago while I was climbing a flight of stairs.").waitFor({
      timeout: 30000,
    });
    simulationSession.checks.push("Simulation turn submission added patient response");

    await page.getByRole("button", { name: "Finish consultation" }).click();
    await page.getByText("Coach feedback").waitFor({ timeout: 20000 });
    await page.getByText("Overall score").waitFor({ timeout: 30000 });
    simulationSession.checks.push("Simulation finalization displayed evaluation output");
  }));

  const logout = routeRecord("logout");
  routes.push(await recordRoute(logout, page, async () => {
    await Promise.all([
      page.waitForURL("**/login", { timeout: 20000 }),
      page.getByRole("button", { name: "Sign out" }).click(),
    ]);
    await page.getByRole("heading", { name: "Enter your workspace" }).waitFor({ timeout: 20000 });
    logout.checks.push("Sign out returned the browser to /login");
  }));

  const output = {
    generatedAt: now(),
    routes,
    apiCalls,
    consoleMessages,
    pageExceptions,
  };

  const outputPath = path.resolve(__dirname, "browser-verify-output.json");
  fs.writeFileSync(outputPath, JSON.stringify(output, null, 2));
  console.log(outputPath);

  await browser.close();
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
