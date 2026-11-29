$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationFramework
$choix = New-Object Microsoft.Win32.OpenFileDialog
$choix.Title = 'Activer le poste de M. Haddar'
$choix.Filter = 'Cle publique SSH (*.pub)|*.pub'
if (!$choix.ShowDialog()) { return }
try {
    $linux = & wsl.exe -d Ubuntu --exec wslpath -u $choix.FileName
    if ($LASTEXITCODE -ne 0) { throw 'WSL Ubuntu est indisponible.' }
    & wsl.exe -d Ubuntu --cd $PSScriptRoot --exec bash autoriser.sh $linux
    if ($LASTEXITCODE -ne 0) { throw "L'activation a echoue. Verifiez la cle publique et votre acces administrateur Fidni." }
    [void][Windows.MessageBox]::Show('Ce PC peut verifier et deposer des brouillons.','Acces Fidni')
} catch { [void][Windows.MessageBox]::Show($_.Exception.Message,'Acces Fidni') }
