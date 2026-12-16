param([string]$InputPptx,[string]$OutputDir)
$ErrorActionPreference = 'Stop'
$fullInput=(Resolve-Path -LiteralPath $InputPptx).Path
$fullOutput=[System.IO.Path]::GetFullPath((Join-Path (Get-Location) $OutputDir))
New-Item -ItemType Directory -Force -Path $fullOutput | Out-Null
$ppApp=New-Object -ComObject PowerPoint.Application
$initialCount=$ppApp.Presentations.Count
try {
 $deck=$ppApp.Presentations.Open($fullInput,$true,$false,$false)
 $report=@()
 foreach($slide in $deck.Slides){
  $slide.Export((Join-Path $fullOutput ('slide-{0:D2}.png' -f $slide.SlideIndex)),'PNG',1920,1080)
  foreach($shape in $slide.Shapes){
   if($shape.HasTextFrame -and $shape.TextFrame.HasText){
    $report+=[PSCustomObject]@{slide=$slide.SlideIndex;name=$shape.Name;text=$shape.TextFrame.TextRange.Text;width=$shape.Width;height=$shape.Height;boundWidth=$shape.TextFrame2.TextRange.BoundWidth;boundHeight=$shape.TextFrame2.TextRange.BoundHeight;left=$shape.Left;top=$shape.Top}
   }
  }
 }
 $report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $fullOutput 'geometry.json') -Encoding utf8
 Write-Output ('Rendered {0} slides' -f $deck.Slides.Count)
 $deck.Close()
} finally {if($initialCount -eq 0 -and $ppApp.Presentations.Count -eq 0){$ppApp.Quit()}}
