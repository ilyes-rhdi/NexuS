const { chromium } = require("playwright");
const fs = require("fs");

const BASE_URL = "http://localhost:3000";

async function testLandingFlow() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.createBrowserContext();
  const page = await context.newPage();

  const results = {
    tests: [],
    startTime: new Date().toISOString(),
  };

  try {
    // Test 1: Landing page loads for anonymous user
    console.log("\n=== TEST 1: Landing page loads for anonymous user ===");
    await page.goto(`${BASE_URL}/landing`);
    const landingTitle = await page.locator("h1").first().textContent();
    const test1Pass = landingTitle?.includes("Clinical Reasoning");
    console.log(`Landing page title: ${landingTitle}`);
    console.log(`✓ Landing page loads: ${test1Pass}`);
    results.tests.push({
      name: "Landing page loads for anonymous user",
      passed: test1Pass,
    });

    // Test 2: CTA button exists and links to /login
    console.log("\n=== TEST 2: CTA buttons point to /login ===");
    const ctaLink = await page.locator('a[href="/login"]').first();
    const ctaExists = await ctaLink.isVisible();
    console.log(`CTA button visible: ${ctaExists}`);
    results.tests.push({ name: "CTA button points to /login", passed: ctaExists });

    // Test 3: Click CTA and navigate to login
    console.log("\n=== TEST 3: Navigate landing -> login via CTA ===");
    await ctaLink.click();
    await page.waitForURL(`${BASE_URL}/login`, { timeout: 5000 });
    const loginHeading = await page.locator("h2").first().textContent();
    const test3Pass = loginHeading?.includes("workspace");
    console.log(`Login page heading: ${loginHeading}`);
    console.log(`✓ Successfully navigated to login: ${test3Pass}`);
    results.tests.push({
      name: "Navigate landing -> login via CTA",
      passed: test3Pass,
    });

    // Test 4: Demo credentials are shown correctly
    console.log("\n=== TEST 4: Demo credentials displayed correctly ===");
    const demoEmailCode = await page
      .locator('code')
      .filter({ hasText: "student@nexus.local" })
      .first();
    const demoEmailVisible = await demoEmailCode.isVisible();
    const credentialsText = await demoEmailCode.textContent();
    console.log(`Demo email shown: ${credentialsText}`);
    console.log(`✓ Correct demo email displayed: ${demoEmailVisible}`);
    results.tests.push({
      name: "Demo credentials show student@nexus.local",
      passed: demoEmailVisible && credentialsText === "student@nexus.local",
    });

    // Test 5: Login form has demo credentials pre-filled
    console.log("\n=== TEST 5: Login form has demo credentials pre-filled ===");
    const emailInput = page.locator('input[type="email"]');
    const passwordInput = page.locator('input[type="password"]');
    const emailValue = await emailInput.inputValue();
    const passwordValue = await passwordInput.inputValue();
    const test5Pass = emailValue === "student@nexus.local" && passwordValue === "Passw0rd!";
    console.log(`Email input: ${emailValue}`);
    console.log(`Password input: ${passwordValue ? "***" : "(empty)"}`);
    console.log(
      `✓ Form pre-filled with correct credentials: ${test5Pass}`
    );
    results.tests.push({
      name: "Login form pre-filled with correct demo credentials",
      passed: test5Pass,
    });

    // Test 6: Submit login and redirect to dashboard
    console.log("\n=== TEST 6: Submit login and redirect to dashboard ===");
    const loginButton = page.locator('button[type="submit"]');
    await loginButton.click();
    try {
      await page.waitForURL(`${BASE_URL}/dashboard`, { timeout: 10000 });
      const dashboardTitle = await page.locator("h1, h2").first().textContent();
      console.log(`Redirected to dashboard: ${dashboardTitle}`);
      console.log(`✓ Login success and redirect works`);
      results.tests.push({
        name: "Submit login and redirect to dashboard",
        passed: true,
      });
    } catch (e) {
      console.log(`✗ Login failed or redirect did not work: ${e.message}`);
      results.tests.push({
        name: "Submit login and redirect to dashboard",
        passed: false,
        error: e.message,
      });
    }

    // Test 7: Authenticated user visiting /landing is redirected to /dashboard
    console.log("\n=== TEST 7: Auth-aware redirect from /landing ===");
    await page.goto(`${BASE_URL}/landing`);
    try {
      await page.waitForURL(`${BASE_URL}/dashboard`, { timeout: 5000 });
      console.log(`✓ Authenticated user auto-redirected from /landing to /dashboard`);
      results.tests.push({
        name: "Authenticated user redirected from /landing to /dashboard",
        passed: true,
      });
    } catch (e) {
      console.log(`✗ Auth-aware redirect did not work: ${e.message}`);
      results.tests.push({
        name: "Authenticated user redirected from /landing to /dashboard",
        passed: false,
        error: e.message,
      });
    }

    // Test 8: Verify other routes are still accessible
    console.log("\n=== TEST 8: Other route accessibility ===");
    const routes = ["/chat", "/library", "/notes", "/simulation"];
    let allRoutesAccessible = true;
    for (const route of routes) {
      try {
        await page.goto(`${BASE_URL}${route}`, { timeout: 5000 });
        const status = page.url().includes(route);
        if (!status) {
          allRoutesAccessible = false;
        }
        console.log(`  ${route}: ${status ? "✓" : "✗"}`);
      } catch (e) {
        allRoutesAccessible = false;
        console.log(`  ${route}: ✗ (${e.message})`);
      }
    }
    results.tests.push({
      name: "All app routes remain accessible",
      passed: allRoutesAccessible,
    });

    // Test 9: Logout and verify landing page is shown for anonymous users
    console.log("\n=== TEST 9: Logout and return to landing page ===");
    const logoutButtons = await page.locator("button").all();
    let foundLogout = false;
    for (const btn of logoutButtons) {
      const text = await btn.textContent();
      if (text?.toLowerCase().includes("logout") || text?.toLowerCase().includes("sign out")) {
        await btn.click();
        foundLogout = true;
        break;
      }
    }
    
    if (foundLogout) {
      try {
        await page.waitForURL((url) => url.toString().includes("/landing") || url.toString().includes("/login"), { timeout: 5000 });
        console.log(`✓ Logout successful, redirected to public page`);
        results.tests.push({
          name: "Logout and return to landing/login",
          passed: true,
        });
      } catch (e) {
        console.log(`✗ Logout redirect failed: ${e.message}`);
        results.tests.push({
          name: "Logout and return to landing/login",
          passed: false,
          error: e.message,
        });
      }
    } else {
      console.log(`- Logout button not found (may not be visible), skipping`);
      results.tests.push({
        name: "Logout and return to landing/login",
        passed: null,
        skipped: true,
      });
    }
  } catch (error) {
    console.error("Test error:", error.message);
    results.error = error.message;
  } finally {
    await browser.close();
  }

  // Summary
  console.log("\n" + "=".repeat(60));
  console.log("TEST SUMMARY");
  console.log("=".repeat(60));
  const passed = results.tests.filter((t) => t.passed === true).length;
  const failed = results.tests.filter((t) => t.passed === false).length;
  const skipped = results.tests.filter((t) => t.skipped).length;
  console.log(`\nTotal: ${results.tests.length} | Passed: ${passed} | Failed: ${failed} | Skipped: ${skipped}`);
  results.tests.forEach((t, i) => {
    const status = t.passed === true ? "✓" : t.passed === false ? "✗" : "⊘";
    console.log(`${i + 1}. ${status} ${t.name}`);
    if (t.error) console.log(`   Error: ${t.error}`);
  });

  results.endTime = new Date().toISOString();
  results.summary = { passed, failed, skipped };

  // Save results
  fs.writeFileSync(
    ".tmp/test-landing-flow-results.json",
    JSON.stringify(results, null, 2)
  );
  console.log(`\nResults saved to .tmp/test-landing-flow-results.json`);

  return failed === 0;
}

testLandingFlow()
  .then((success) => {
    process.exit(success ? 0 : 1);
  })
  .catch((error) => {
    console.error("Fatal error:", error);
    process.exit(1);
  });
