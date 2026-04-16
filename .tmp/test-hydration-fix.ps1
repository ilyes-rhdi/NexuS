# Comprehensive route testing and hydration verification
$baseUrl = "http://localhost:3000"
$routes = @(
  "/",
  "/landing",
  "/login",
  "/dashboard",
  "/chat",
  "/library",
  "/notes",
  "/simulation"
)

Write-Host "=============================================="
Write-Host "Comprehensive Route Testing"
Write-Host "=============================================="

$results = @()

foreach ($route in $routes) {
  try {
    $response = Invoke-WebRequest -Uri "$baseUrl$route" -ErrorAction Stop -TimeoutSec 10
    Write-Host "✓ [$($response.StatusCode)] $route"
    $results += @{route=$route; status=$response.StatusCode; success=$true}
  }
  catch {
    Write-Host "✗ FAIL: $route - $($_.Exception.Message)"
    $results += @{route=$route; status="ERROR"; success=$false}
  }
}

Write-Host ""
Write-Host "=============================================="
Write-Host "Hydration Error Check"
Write-Host "=============================================="

# Check Docker logs for hydration warnings
$logs = docker logs nexus-web 2>&1 | Out-String
$hydrationIssues = @()

if ($logs -match 'hydrat|mismatch') {
  Write-Host "✗ Hydration warnings FOUND:" -ForegroundColor Red
  $logs | Select-String 'hydrat|mismatch' | ForEach-Object { 
    Write-Host "  $_"
    $hydrationIssues += $_
  }
} else {
  Write-Host "✓ No hydration warnings detected" -ForegroundColor Green
}

Write-Host ""
Write-Host "=============================================="
Write-Host "Summary"
Write-Host "=============================================="

$passed = ($results | Where-Object { $_.success }).Count
$failed = ($results | Where-Object { !$_.success }).Count

Write-Host "Routes tested: $($results.Count)"
Write-Host "Routes working: $passed"
Write-Host "Routes failed: $failed"
Write-Host "Hydration issues: $($hydrationIssues.Count)"

if ($failed -eq 0 -and $hydrationIssues.Count -eq 0) {
  Write-Host ""
  Write-Host "✓ ALL TESTS PASSED - No hydration errors detected" -ForegroundColor Green
} else {
  Write-Host ""
  Write-Host "✗ Some tests failed or hydration issues detected" -ForegroundColor Red
}
