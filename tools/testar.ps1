# Joga a mesma partida no jogo GameMaker e na versao de referencia e compara o rasto e as imagens.
#   powershell -File tools\testar.ps1 [-Sementes 7,11] [-Onde windows|browser] [-Pasta C:\algures]
# Precisa do jogo compilado (tools\compilar.ps1, e para o browser tambem tools\pagina.py),
# de Node com Playwright e de Python com Pillow.
param([string]$Sementes = "7", [string]$Onde = "windows", [string]$Pasta = "$env:TEMP\ju-adventures-teste")
$raiz = Split-Path $PSScriptRoot -Parent
$dados = "$env:LOCALAPPDATA\Ju_2_0"
$jogo = Get-ChildItem "$raiz\build\windows\*.exe" | Select-Object -First 1
# nome, modo de teste, janela de Windows, ecra do jogo que essa janela mostra, toque
$formatos = @(@('normal', 'fotos', 1280, 720, 413, 232, 0), @('comprido', 'fotos,comprido', 1200, 540, 516, 232, 0),
    @('alto', 'fotos,alto', 1000, 720, 412, 297, 0), @('toque', 'fotos,comprido,toque', 1200, 540, 516, 232, 1))
$falhas = 0
New-Item -ItemType Directory -Force $dados, $Pasta | Out-Null
foreach ($semente in $Sementes.Split(",")) {
    node "$raiz\tools\prova.js" guiao $semente $Pasta | Out-Null
    $guiao = "$Pasta\teste_guiao.txt"
    foreach ($f in $formatos) {
        $ref = "$Pasta\ref_${semente}_$($f[0])"; $gm = "$Pasta\${Onde}_${semente}_$($f[0])"
        # A referencia desenha-se na janela de Windows; para o browser, numa pagina do tamanho do ecra do jogo
        $lado = if ($Onde -eq 'browser') { 4, 5 } else { 2, 3 }
        node "$raiz\tools\prova.js" web $guiao $ref $f[$lado[0]] $f[$lado[1]] $f[6] $semente | Out-Null
        if ($Onde -eq 'browser') {
            # No browser a pagina tem o tamanho do ecra do jogo, para a fotografia sair pixel por pixel
            $modo = if ($f[6]) { 'fotos,toque' } else { 'fotos' }
            node "$raiz\tools\prova.js" browser "$raiz\web" $gm $f[4] $f[5] "JA_TEST=$modo" "JA_SEMENTE=$semente" $guiao | Out-Null
        } else {
            Copy-Item $guiao $dados
            Remove-Item "$dados\teste_*.png", "$dados\teste_rasto.txt", "$dados\teste_erro.txt" -ErrorAction SilentlyContinue
            $env:JA_TEST = $f[1]; $env:JA_SEMENTE = "$semente"
            $p = Start-Process $jogo.FullName -PassThru
            if (-not $p.WaitForExit(180000)) { Stop-Process -Id $p.Id; "semente $semente $($f[0]): o jogo nao fechou" }
            New-Item -ItemType Directory -Force $gm | Out-Null
            Copy-Item "$dados\teste_*.png", "$dados\teste_rasto.txt" $gm -ErrorAction SilentlyContinue
            if (Test-Path "$dados\teste_erro.txt") { Get-Content "$dados\teste_erro.txt" -TotalCount 10 }
        }
        $linhas = python "$raiz\tools\compara.py" $ref $gm "$Pasta\dif_${Onde}_${semente}_$($f[0])"
        $rasto = $linhas | Where-Object { $_ -match '^rasto' }
        $serio = @($linhas | Where-Object { $_ -match 'a s.rio:\s+[1-9]|FALTA|tamanhos' })
        if ($rasto -notmatch 'todos iguais') { $falhas++ }
        "$Onde, semente $semente, $($f[0]): $rasto; imagens com diferencas a serio: $($serio.Count) $(($serio | ForEach-Object { $_.Split(' ')[0] }) -join ',')"
    }
}
Remove-Item Env:JA_TEST, Env:JA_SEMENTE -ErrorAction SilentlyContinue
exit $falhas