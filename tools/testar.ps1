# Joga a mesma partida no jogo GameMaker e na versao web e compara o rasto e as imagens.
#   powershell -File tools\testar.ps1 [-Sementes 7,11] [-Pasta C:\algures]
# Precisa do jogo compilado (tools\compilar.ps1), de Node com Playwright e de Python com Pillow.
param([string]$Sementes = "7", [string]$Pasta = "$env:TEMP\ju-adventures-teste")
$raiz = Split-Path $PSScriptRoot -Parent
$dados = "$env:LOCALAPPDATA\Ju_2_0"
$jogo = Get-ChildItem "$raiz\build\windows\*.exe" | Select-Object -First 1
$formatos = @(@('normal', 'fotos', 1280, 720, 0), @('comprido', 'fotos,comprido', 1200, 540, 0), @('alto', 'fotos,alto', 1000, 720, 0), @('toque', 'fotos,comprido,toque', 1200, 540, 1))
$falhas = 0
New-Item -ItemType Directory -Force $dados, $Pasta | Out-Null
foreach ($semente in $Sementes.Split(",")) {
    node "$raiz\tools\prova.js" guiao $semente $dados | Out-Null
    foreach ($f in $formatos) {
        $web = "$Pasta\web_${semente}_$($f[0])"; $gm = "$Pasta\gm_${semente}_$($f[0])"
        node "$raiz\tools\prova.js" web "$dados\teste_guiao.txt" $web $f[2] $f[3] $f[4] $semente | Out-Null
        Remove-Item "$dados\teste_*.png", "$dados\teste_rasto.txt", "$dados\teste_erro.txt" -ErrorAction SilentlyContinue
        $env:JA_TEST = $f[1]; $env:JA_SEMENTE = "$semente"
        $p = Start-Process $jogo.FullName -PassThru
        if (-not $p.WaitForExit(180000)) { Stop-Process -Id $p.Id; "semente $semente $($f[0]): o jogo nao fechou" }
        New-Item -ItemType Directory -Force $gm | Out-Null
        Copy-Item "$dados\teste_*.png", "$dados\teste_rasto.txt" $gm -ErrorAction SilentlyContinue
        if (Test-Path "$dados\teste_erro.txt") { Get-Content "$dados\teste_erro.txt" -TotalCount 10 }
        $linhas = python "$raiz\tools\compara.py" $web $gm "$Pasta\dif_${semente}_$($f[0])"
        $rasto = $linhas | Where-Object { $_ -match '^rasto' }
        $serio = @($linhas | Where-Object { $_ -match 'a s.rio:\s+[1-9]|FALTA|tamanhos' })
        if ($rasto -notmatch 'todos iguais') { $falhas++ }
        "semente $semente $($f[0]): $rasto; imagens com diferencas a serio: $($serio.Count) $(($serio | ForEach-Object { $_.Split(' ')[0] }) -join ',')"
    }
}
Remove-Item Env:JA_TEST, Env:JA_SEMENTE -ErrorAction SilentlyContinue
exit $falhas
