$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$final=Join-Path $root 'reports\presentation\NYC Taxi Flow - Sections 05-06.pptx'
$test=Join-Path $root '.build\native-edit-check.pptx'
$app=New-Object -ComObject PowerPoint.Application
try {
 Copy-Item -LiteralPath $final -Destination $test -Force
 $deck=$app.Presentations.Open($test,$false,$false,$false)
 $charts=@()
 foreach($slide in $deck.Slides){foreach($shape in $slide.Shapes){if($shape.HasChart -eq -1){$charts+=@{slide=$slide.SlideIndex;shape=$shape}}}}
 if($charts.Count -ne 6){throw 'Expected six editable charts'}
 $shape=$charts[0].shape
 $shape.Width=$shape.Width+10
 $shape.Chart.HasTitle=$true
 $shape.Chart.ChartTitle.Text='Editable chart test'
 $deck.Save()
 $deck.Close()
 $again=$app.Presentations.Open($test,$true,$false,$false)
 $first=$again.Slides.Item(12).Shapes | Where-Object {$_.HasChart -eq -1} | Select-Object -First 1
 if($first.Chart.ChartTitle.Text -ne 'Editable chart test'){throw 'Chart edit did not survive roundtrip'}
 Write-Output ('PowerPoint edit/save/reopen passed; native chart count: {0}' -f $charts.Count)
 $again.Close()
 $reference=$app.Presentations.Open((Join-Path $env:USERPROFILE 'Downloads\NYC Taxi Flow .pptx'),$true,$false,$false)
 $reference.Slides.Item(4).Export((Join-Path $root '.build\reference\current-slide4.png'),'PNG',1920,1080)
 $reference.Slides.Item(11).Export((Join-Path $root '.build\reference\current-slide11.png'),'PNG',1920,1080)
 $reference.Close()
} finally {$app.Quit()}
