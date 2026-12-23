# 카드 HTML을 ?layers 모드로 열어 줄 단위 텍스트·도형 좌표를 <topic>/adobe-express/build/layers.json에 저장한다.
# 사진(.cover-photo 등 overflow:hidden 크롭)은 보이는 영역 그대로 Chrome으로 원본 해상도 캡처한다.
# 사용: powershell -ExecutionPolicy Bypass -File tools/cardkit/extract_layers.ps1 -Topic content/<slug>
param([Parameter(Mandatory)][string]$Topic)
$ErrorActionPreference = 'Continue'
$root = (Resolve-Path $Topic).Path
$src = Join-Path $root 'source'
$build = Join-Path $root 'adobe-express/build'
New-Item -ItemType Directory -Force $build | Out-Null
$chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
# 열려 있는 Chrome에 넘어가 빈 결과가 오지 않도록 헤드리스 전용 프로필을 쓴다
$hp = Join-Path $env:TEMP 'cardkit-headless'
$cards = @()
foreach ($html in Get-ChildItem $src -Filter '*.html' | Where-Object Name -match '^\d\d\.html$' | Sort-Object Name) {
  $n = $html.BaseName
  $url = ([Uri]$html.FullName).AbsoluteUri
  # 사진이 든 카드는 가끔 빈 DOM이 돌아온다: 카드마다 최대 5번 다시 시도
  for ($try = 0; $try -lt 5; $try++) {
    $dom = & $chrome --headless=new "--user-data-dir=$hp" --disable-gpu --allow-file-access-from-files --virtual-time-budget=4000 --window-size=1080,1350 --dump-dom "$url`?layers" 2>$null | Out-String
    $m = [regex]::Match($dom, '<pre id="layers-out">(.*?)</pre>', 'Singleline')
    if ($m.Success) { break }
    Start-Sleep -Milliseconds 500
  }
  if (-not $m.Success) { throw "layers not found: $n (build.py가 tools/cardkit/layers.js를 포함했는지 확인)" }
  $data = [System.Net.WebUtility]::HtmlDecode($m.Groups[1].Value) | ConvertFrom-Json
  # 배경(프레임·박스·선·도식 등 글자 외 전부)을 한 장 이미지로: PPTX 슬라이드 배경으로 넣어 클릭되지 않게 한다
  & $chrome --headless=new "--user-data-dir=$hp" --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --allow-file-access-from-files --virtual-time-budget=4000 --window-size=1080,1350 "--screenshot=$(Join-Path $build "$n-bg.png")" "$url`?bg" 2>$null | Out-Null
  $i = 0
  foreach ($s in $data.shapes | Where-Object type -eq 'photo') {
    $i++
    $k = [math]::Max(1, $s.img.naturalW / $s.img.w)
    $page = Join-Path $src "_crop-$n-$i.html"
    $html = "<!doctype html><html><body style='margin:0;overflow:hidden'><div style='position:relative;width:$($s.w)px;height:$($s.h)px;overflow:hidden'>" +
      "<img src='$($s.src)' style='position:absolute;width:$($s.img.w)px;left:$($s.img.x - $s.x)px;top:$($s.img.y - $s.y)px'></div></body></html>"
    [IO.File]::WriteAllText($page, $html, (New-Object Text.UTF8Encoding $false))
    $out = Join-Path $build "$n-photo$i.png"
    # 투명 배경으로 캡처한다: 흰색으로 채우면 로고가 카드 테두리 선을 덮어 끊긴다 (2026-12-23 대표 지적)
    & $chrome --headless=new "--user-data-dir=$hp" --disable-gpu --hide-scrollbars --default-background-color=00000000 --allow-file-access-from-files --virtual-time-budget=3000 "--force-device-scale-factor=$k" "--window-size=$([int]$s.w),$([int]$s.h)" "--screenshot=$out" ([Uri]$page).AbsoluteUri 2>$null | Out-Null
    Remove-Item -LiteralPath $page
    $s | Add-Member -NotePropertyName file -NotePropertyValue "$n-photo$i.png" -Force
  }
  $cards += [pscustomobject]@{card = $n; bg = "$n-bg.png"; lines = $data.lines; shapes = $data.shapes}
  "$n : $(@($data.lines).Count) lines, $(@($data.shapes).Count) shapes"
}
[IO.File]::WriteAllText((Join-Path $build 'layers.json'), ($cards | ConvertTo-Json -Depth 8), (New-Object Text.UTF8Encoding $false))
