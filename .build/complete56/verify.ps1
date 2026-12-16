$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$file=Join-Path $root 'reports\presentation\NYC Taxi Flow - Sections 05-06 Complete.pptx'
$tmpFile=Join-Path $root '.build\complete56\edit-check.pptx'
Copy-Item -LiteralPath $file -Destination $tmpFile -Force
$app=New-Object -ComObject PowerPoint.Application
$initialCount=$app.Presentations.Count
try {
 $deck=$app.Presentations.Open($tmpFile,$false,$false,$false)
 if($deck.Slides.Count -ne 10){throw 'Expected ten Section 05-06 slides'}
 $noteResults=@();$charts=@();$tables=0;$zones=0
 foreach($slide in $deck.Slides){
  $text=@()
  foreach($shape in $slide.NotesPage.Shapes){if($shape.HasTextFrame -and $shape.TextFrame.HasText){$text+=$shape.TextFrame.TextRange.Text}}
  $note=$text -join "`n"
  if(-not $note.Contains('Naskah') -or -not $note.Contains('Transisi')){throw ('Missing Indonesian notes on slide '+$slide.SlideIndex)}
  $noteResults+=[PSCustomObject]@{slide=$slide.SlideIndex;notes=$note}
  foreach($shape in $slide.Shapes){if($shape.HasChart -eq -1){$charts+=$shape};if($shape.HasTable -eq -1){$tables++};if($shape.Name.StartsWith('Zone ')){$zones++}}
 }
 if($charts.Count -ne 8 -or $tables -ne 1 -or $zones -ne 262){throw ('Unexpected editable content: '+$charts.Count+' charts, '+$tables+' tables, '+$zones+' zones')}
 $charts[0].Width=$charts[0].Width+10
 $charts[0].Chart.HasTitle=$true;$charts[0].Chart.ChartTitle.Text='Editable chart check'
 $deck.Save();$deck.Close()
 $again=$app.Presentations.Open($tmpFile,$true,$false,$false)
 $changed=$again.Slides.Item(2).Shapes | Where-Object {$_.HasChart -eq -1} | Select-Object -First 1
 if($changed.Chart.ChartTitle.Text -ne 'Editable chart check'){throw 'Chart edit did not persist'}
 $again.Close()
 $noteResults | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $root '.build\complete56\native-notes.json') -Encoding utf8
 Write-Output 'Verified 10 Indonesian scripts, 8 editable charts, 1 editable table and 262 editable map zones; chart editing survived save/reopen'
} finally {if($initialCount -eq 0 -and $app.Presentations.Count -eq 0){$app.Quit()}}
