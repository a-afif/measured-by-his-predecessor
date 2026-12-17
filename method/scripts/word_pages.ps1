param([string]$Docx, [string]$OutJson, [string]$HeadingsFile)
# Reads the page of each heading (and the page count) from Word in print layout. No saving, no export.
$heads = Get-Content -LiteralPath $HeadingsFile -Encoding UTF8
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    $d = $w.Documents.Open($Docx, $false, $true)
    $d.Windows.Item(1).View.Type = 3
    $d.Repaginate()
    $pages = $d.ComputeStatistics(2)
    $res = @{}
    $res["__pages__"] = $pages
    foreach ($p in $d.Paragraphs) {
        $t = $p.Range.Text.Trim()
        if ($t.Length -gt 0 -and $t.Length -lt 90 -and ($heads -contains $t) -and -not $res.ContainsKey($t)) {
            $res[$t] = $p.Range.Information(3)
        }
    }
    ($res | ConvertTo-Json) | Out-File -LiteralPath $OutJson -Encoding utf8
    Write-Output ("pages " + $pages + "; headings found " + ($res.Count - 1) + " of " + $heads.Count)
    $d.Close(0)
} finally {
    $w.Quit()
}
