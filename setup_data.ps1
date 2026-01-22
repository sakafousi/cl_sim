# PowerShell script to move data files to data/ directory
# Run this script if the files haven't been moved automatically

$dataDir = "data"
if (-not (Test-Path $dataDir)) {
    New-Item -ItemType Directory -Path $dataDir | Out-Null
}

$files = @("ucl_current_points.xlsx", "ucl_matches.xlsx")

foreach ($file in $files) {
    if (Test-Path $file) {
        Write-Host "Moving $file to $dataDir/..."
        Move-Item -Path $file -Destination $dataDir -Force -ErrorAction Stop
        Write-Host "Successfully moved $file"
    } else {
        Write-Host "File $file not found in current directory"
    }
}

Write-Host "Data files setup complete!"
