$baseUrl = "http://localhost:3000"
$routes = @("/", "/landing", "/login", "/dashboard", "/chat", "/library", "/notes", "/simulation")

Write-Host "=============================================="
Write-Host "Comprehensive Route Testing"
Write-Host "=============================================="

$results = @()

foreach ($route in $routes) {
  try {
    $response = Invoke-WebRequest -Uri "$baseUrl$route" -ErrorAction Stop -TimeoutSec 10
    Write-Host "PASS: [$($response.StatusCode)] $route"
    $results += @{route=$route; status=$response.StatusCode; success=$true}
  }
  catch {
    Write-Host "FAIL: $route"
    $results += @{route=$route; status="ERROR"; success=$false}
  }
}

Write-Host ""
Write-Host "=============================================="
Write-Host "Hydration Error Check"
Write-Host "=============================================="

$logs = docker logs nexus-web 2>&1 | Out-String
$hydrationCount = 0

if ($logs -match 'hydrat') {
  Write-Host "HYDRATION WARNINGS FOUND"
  $hydrationCount = ($logs | Select-String 'hydrat' | Measure-Object).Count
} else {
  Write-Host "No hydration warnings detected"
}

Write-Host ""
Write-Host "=============================================="
Write-Host "Summary"
Write-Host "=============================================="

$passed = ($results | Where-Object { $_.success }).Count
$failed = ($results | Where-Object { !$_.success }).Count

Write-Host "Routes: $passed working, $failed failed (out of $($results.Count))"
Write-Host "Hydration issues: $hydrationCount"

if ($failed -eq 0 -and $hydrationCount -eq 0) {
  Write-Host ""
  Write-Host "ALL TESTS PASSED"
} else {
  Write-Host ""
  Write-Host "SOME ISSUES DETECTED"
}
