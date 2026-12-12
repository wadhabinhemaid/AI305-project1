$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    docker build -t ai305-task4 .
    if ($LASTEXITCODE -ne 0) { throw 'Docker build failed.' }

    $container = docker run --detach --publish 127.0.0.1:5000:5000 ai305-task4
    if ($LASTEXITCODE -ne 0) { throw 'Docker run failed.' }
} finally {
    Pop-Location
}

$car = @{
    Make = 'Toyota'
    Type = 'Camry'
    Year = 2018
    Origin = 'Saudi'
    Color = 'White'
    Options = 'Full'
    Engine_Size = 2.5
    Fuel_Type = 'Gas'
    Mileage = 90000
    Region = 'Riyadh'
    Gear_Type = 'Automatic'
}
$baseUrl = 'http://127.0.0.1:5000'
$priceRequest = @{
    Uri = "$baseUrl/predict-price"
    Method = 'Post'
    ContentType = 'application/json'
    Body = ($car | ConvertTo-Json -Compress)
    TimeoutSec = 3
}

try {
    # Wait for Flask to load both models before checking the responses.
    for ($attempt = 1; $attempt -le 15; $attempt++) {
        try {
            $price = Invoke-RestMethod @priceRequest
            break
        } catch [System.Net.Http.HttpRequestException] {
            if ($attempt -eq 15) { throw }
            Start-Sleep -Seconds 1
        }
    }
    if ($null -eq $price.price_sar -or [math]::Round($price.price_sar) -ne 77255) {
        throw 'Price differs from the Task 2 notebook result.'
    }
    Write-Output "POST /predict-price: $($price | ConvertTo-Json -Compress)"

    $car.Remove('Gear_Type')
    $car.Price_numeric = 75000
    $gear = Invoke-RestMethod -Uri "$baseUrl/predict-gear-type" -Method Post `
        -ContentType 'application/json' -Body ($car | ConvertTo-Json -Compress) -TimeoutSec 3
    if ($gear.gear_type -ne 'Automatic') {
        throw 'Gear type differs from the Task 3 notebook result.'
    }
    Write-Output "POST /predict-gear-type: $($gear | ConvertTo-Json -Compress)"
} finally {
    docker logs $container
}
