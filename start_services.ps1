# 一键启动本地 MySQL 与 litemall 商城服务（Windows PowerShell）
# 用法：在项目根目录执行  .\start_services.ps1
# 每个服务会在独立的 PowerShell 窗口中运行，关闭该窗口即停止对应服务。

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
$MySQLBase = "D:\MySQL\mysql-8.4.9-winx64"
$MySQLExe = Join-Path $MySQLBase "bin\mysqld.exe"
$DataDir = "D:\MySQL\instance\data"
$Jar = Join-Path $Root "api_auto_framework\libs\litemall-wx-api-0.1.0-exec.jar"

function Test-Port([int]$Port) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $client.Connect("127.0.0.1", $Port)
        return $true
    } catch {
        return $false
    } finally {
        $client.Close()
    }
}

if (-not (Test-Path $MySQLExe)) {
    throw "未找到 MySQL 程序：$MySQLExe，请先确认 D 盘 MySQL 安装路径。"
}
if (-not (Test-Path $Jar)) {
    throw "未找到商城服务 jar：$Jar"
}

if (Test-Port 3306) {
    Write-Host "[OK] MySQL 已在 3306 运行，跳过启动。" -ForegroundColor Green
} else {
    $mysqlArgs = "--basedir=`"$MySQLBase`" --datadir=`"$DataDir`" --port=3306 --bind-address=127.0.0.1 --character-set-server=utf8mb4"
    Start-Process -FilePath $MySQLExe -ArgumentList $mysqlArgs -WorkingDirectory $Root
    Write-Host "[START] MySQL 已在新窗口启动，等待 3306 就绪..." -ForegroundColor Cyan
    for ($i = 0; $i -lt 30; $i++) {
        if (Test-Port 3306) { Write-Host "[OK] MySQL 就绪。" -ForegroundColor Green; break }
        Start-Sleep -Seconds 1
    }
}

if (Test-Port 8081) {
    Write-Host "[OK] 商城服务已在 8081 运行，跳过启动。" -ForegroundColor Green
} else {
    $javaArgs = "-jar `"$Jar`" --server.port=8081"
    Start-Process -FilePath "java" -ArgumentList $javaArgs -WorkingDirectory $Root
    Write-Host "[START] 商城服务已在新窗口启动，等待 8081 就绪（约 20 秒）..." -ForegroundColor Cyan
    for ($i = 0; $i -lt 60; $i++) {
        if (Test-Port 8081) { Write-Host "[OK] 商城服务就绪：http://127.0.0.1:8081" -ForegroundColor Green; break }
        Start-Sleep -Seconds 1
    }
}

Write-Host ""
Write-Host "服务就绪后可运行全量测试：" -ForegroundColor Yellow
Write-Host '  $env:TEST_DB_NAME = "test"; $env:TEST_DB_USER = "test_user"; $env:TEST_DB_PASS = "test_pass_123"' -ForegroundColor Yellow
Write-Host "  .\.venv\Scripts\pytest.exe -q" -ForegroundColor Yellow
