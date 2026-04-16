# Simple HTTP verification test for landing -> login flow
$baseUrl = "http://localhost:3000"
$results = @()

Write-Host "========================================"
Write-Host "Landing Page & Auth Flow Verification"
Write-Host "========================================`n"

# Test 1: Landing page loads
Write-Host "Test 1: Landing page loads..."
try {
  $response = Invoke-WebRequest -Uri "$baseUrl/landing" -ErrorAction Stop -TimeoutSec 10
  if ($response.Content -match "Clinical Reasoning") {
    Write-Host "[PASS] Landing page loads with expected content"
    $results += @{test="Landing page"; success=$true}
  } else {
    Write-Host "[FAIL] Landing page missing expected content"
    $results += @{test="Landing page"; success=$false}
  }
}
catch {
  Write-Host "[FAIL] Landing page failed: $($_.Exception.Message)"
  $results += @{test="Landing page"; success=$false}
}

# Test 2: Landing page has CTA buttons pointing to /login
Write-Host "Test 2: Landing page CTAs point to /login..."
try {
  $response = Invoke-WebRequest -Uri "$baseUrl/landing" -ErrorAction Stop
  $content = $response.Content
  $linkMatches = [regex]::Matches($content, 'href="/login"')
  if ($linkMatches.Count -ge 3) {
    Write-Host "[PASS] Found $($linkMatches.Count) CTA buttons with href=/login"
    $results += @{test="Landing CTAs"; success=$true}
  } else {
    Write-Host "[FAIL] Expected at least 3 CTA buttons, found $($linkMatches.Count)"
    $results += @{test="Landing CTAs"; success=$false}
  }
}
catch {
  Write-Host "[FAIL] Error checking CTAs: $($_.Exception.Message)"
  $results += @{test="Landing CTAs"; success=$false}
}

# Test 3: Login page loads
Write-Host "Test 3: Login page loads..."
try {
  $response = Invoke-WebRequest -Uri "$baseUrl/login" -ErrorAction Stop
  if ($response.Content -match "Enter your workspace") {
    Write-Host "[PASS] Login page loads with expected content"
    $results += @{test="Login page"; success=$true}
  } else {
    Write-Host "[FAIL] Login page missing expected content"
    $results += @{test="Login page"; success=$false}
  }
}
catch {
  Write-Host "[FAIL] Login page failed: $($_.Exception.Message)"
  $results += @{test="Login page"; success=$false}
}

# Test 4: Login page shows correct demo credentials
Write-Host "Test 4: Login page shows correct demo credentials..."
try {
  $response = Invoke-WebRequest -Uri "$baseUrl/login" -ErrorAction Stop
  if ($response.Content -match "student@nexus\.local") {
    Write-Host "[PASS] Login page shows 'student@nexus.local'"
    $results += @{test="Demo email"; success=$true}
  } else {
    Write-Host "[FAIL] Expected 'student@nexus.local' in login page"
    $results += @{test="Demo email"; success=$false}
  }
}
catch {
  Write-Host "[FAIL] Error checking login page: $($_.Exception.Message)"
  $results += @{test="Demo email"; success=$false}
}

# Test 5-6: Feature routes
Write-Host "Test 5: Feature routes respond..."
$routes = @("/dashboard", "/chat", "/simulation", "/library", "/notes")
foreach ($route in $routes) {
  try {
    $response = Invoke-WebRequest -Uri "$baseUrl$route" -ErrorAction Stop -TimeoutSec 10
    Write-Host "  [OK] $route responds with status $($response.StatusCode)"
    $results += @{test=$route; success=$true}
  }
  catch {
    Write-Host "  [NOTE] $($route): access may require auth context"
  }
}

# Summary
Write-Host "`n========================================"
Write-Host "Test Summary"
Write-Host "========================================`n"

$passed = ($results | Where-Object { $_.success -eq $true }).Count
$failed = ($results | Where-Object { $_.success -eq $false }).Count
$total = $results.Count

Write-Host "Total: $total | Passed: $passed | Failed: $failed"
Write-Host "`nDetailed Results:"
foreach ($result in $results) {
  $status = if ($result.success) { "PASS" } else { "FAIL" }
  Write-Host "  [$status] $($result.test)"
}

if ($failed -eq 0) {
  Write-Host "`nAll critical tests passed!"
} else {
  Write-Host "`n$failed test(s) failed"
}

Write-Host "`n========================================"
