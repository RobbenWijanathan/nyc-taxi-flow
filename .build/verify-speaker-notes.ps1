$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$file=Join-Path $root 'reports\presentation\NYC Taxi Flow - Sections 05-06 - Speaker Notes.pptx'
$out=Join-Path $root '.build\notes-previews'
New-Item -ItemType Directory -Path $out -Force | Out-Null
$app=New-Object -ComObject PowerPoint.Application
$initialCount=$app.Presentations.Count
try {
 $deck=$app.Presentations.Open($file,$true,$false,$false)
 $report=@()
 for($i=11;$i -le 18;$i++){
  $s=$deck.Slides.Item($i)
  $s.Export((Join-Path $out ('slide-{0:D2}.png' -f $i)),'PNG',1920,1080)
  $noteText=@()
  foreach($shape in $s.NotesPage.Shapes){
   if($shape.HasTextFrame -and $shape.TextFrame.HasText){
    $noteText+=$shape.TextFrame.TextRange.Text
   }
  }
  $text=$noteText -join "`n"
  if(-not $text.Contains('Talk track') -or -not $text.Contains('Transition') -or -not $text.Contains('Sources')){throw ('Missing speaker notes on slide '+$i)}
  $report+=[PSCustomObject]@{slide=$i;notes=$text}
 }
 $report | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $out 'native-speaker-notes.json') -Encoding utf8
 Write-Output ('PowerPoint verified '+$report.Count+' sets of native speaker notes')
 $deck.Close()
} finally {if($initialCount -eq 0 -and $app.Presentations.Count -eq 0){$app.Quit()}}
