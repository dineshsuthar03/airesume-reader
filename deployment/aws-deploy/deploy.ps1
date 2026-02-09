# PowerShell script to deploy AI Resume Reader to AWS
param(
    [string]$ServerIP = "13.63.31.173",
    [string]$SSHKey = "C:\2026\practice\dinesh_password.pem",
    [string]$Username = "ubuntu",
    [string]$Domain = "",
    [string]$BackendSubdomain = "airesumeapi",
    [string]$FrontendSubdomain = "airesume",
    [string]$GroqAPIKey = ""
)

$ErrorActionPreference = "Stop"

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "AI Resume Reader - AWS Deployment" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

function Invoke-SSHCommand {
    param([string]$Command)
    $result = ssh -i $SSHKey -o StrictHostKeyChecking=no "$Username@$ServerIP" $Command 2>&1
    return $result
}

function Copy-ToServer {
    param([string]$LocalPath, [string]$RemotePath)
    scp -i $SSHKey -o StrictHostKeyChecking=no -r $LocalPath "${Username}@${ServerIP}:${RemotePath}" 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "SCP failed for: $LocalPath"
    }
}

try {
    Write-Host "Step 1: Testing SSH..." -ForegroundColor Cyan
    Invoke-SSHCommand "echo 'Connected'"
    Write-Host "✓ SSH OK" -ForegroundColor Green
    Write-Host ""

    Write-Host "Step 2: Checking Docker..." -ForegroundColor Cyan
    $dockerCheck = Invoke-SSHCommand "command -v docker >/dev/null 2>&1 && echo 'installed' || echo 'not_installed'"
    
    if ($dockerCheck -like "*not_installed*") {
        Write-Host "Installing Docker..." -ForegroundColor Yellow
        Copy-ToServer "$PSScriptRoot\01-install-docker.sh" "/tmp/install-docker.sh"
        Invoke-SSHCommand "chmod +x /tmp/install-docker.sh"
        Invoke-SSHCommand "sudo /tmp/install-docker.sh"
        Write-Host "✓ Docker installed" -ForegroundColor Green
    } else {
        Write-Host "✓ Docker already installed" -ForegroundColor Green
    }
    Write-Host ""

    Write-Host "Step 3: Creating directory..." -ForegroundColor Cyan
    Invoke-SSHCommand "mkdir -p /home/ubuntu/ai-resume-reader"
    Write-Host "✓ Directory created" -ForegroundColor Green
    Write-Host ""

    Write-Host "Step 4: Uploading files..." -ForegroundColor Cyan
    Push-Location "$PSScriptRoot\..\.."
    Copy-ToServer "." "/home/ubuntu/ai-resume-reader/"
    Pop-Location
    Write-Host "✓ Files uploaded" -ForegroundColor Green
    Write-Host ""

    if ($GroqAPIKey) {
        Write-Host "Step 5: Configuring environment..." -ForegroundColor Cyan
        $secretKey = -join ((1..32) | ForEach-Object { '{0:x2}' -f (Get-Random -Maximum 256) })
        $envContent = "DATABASE_URL=sqlite:///./resume_reader.db`nSECRET_KEY=$secretKey`nALGORITHM=HS256`nACCESS_TOKEN_EXPIRE_MINUTES=30`nGROQ_API_KEY=$GroqAPIKey`nMAX_FILE_SIZE=10485760`nALLOWED_EXTENSIONS=.pdf,.png,.jpg,.jpeg"
        $tempEnv = "$env:TEMP\backend_$(Get-Random).env"
        $envContent | Out-File -FilePath $tempEnv -Encoding ASCII -NoNewline
        Copy-ToServer $tempEnv "/tmp/backend.env"
        Invoke-SSHCommand "mv /tmp/backend.env /home/ubuntu/ai-resume-reader/backend/.env"
        Remove-Item $tempEnv
        Write-Host "✓ Environment configured" -ForegroundColor Green
        Write-Host ""
    }

    Write-Host "Step 6: Deploying..." -ForegroundColor Cyan
    Copy-ToServer "$PSScriptRoot\03-deploy-app.sh" "/tmp/deploy-app.sh"
    Invoke-SSHCommand "chmod +x /tmp/deploy-app.sh"
    Invoke-SSHCommand "cd /home/ubuntu/ai-resume-reader; /tmp/deploy-app.sh"
    Start-Sleep -Seconds 20
    Write-Host "✓ Deployed" -ForegroundColor Green
    Write-Host ""

    Write-Host "Step 7: Creating admin user..." -ForegroundColor Cyan
    $adminScript = "import bcrypt, sqlite3, os`npassword = 'admin123'`nhashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')`ndb_path = '/home/ubuntu/ai-resume-reader/backend/resume_reader.db'`nos.makedirs(os.path.dirname(db_path), exist_ok=True)`nconn = sqlite3.connect(db_path)`ncursor = conn.cursor()`ncursor.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username VARCHAR(50) UNIQUE NOT NULL, email VARCHAR(100) UNIQUE NOT NULL, hashed_password VARCHAR(255) NOT NULL, is_active BOOLEAN DEFAULT 1, is_admin BOOLEAN DEFAULT 0, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')`ncursor.execute('INSERT OR REPLACE INTO users (id, username, email, hashed_password, is_active, is_admin) VALUES (1, `"admin`", `"admin@example.com`", ?, 1, 1)', (hashed,))`nconn.commit()`nconn.close()`nprint('Admin user created')"
    $tempScript = "$env:TEMP\admin_$(Get-Random).py"
    $adminScript | Out-File -FilePath $tempScript -Encoding ASCII
    Copy-ToServer $tempScript "/tmp/create_admin.py"
    Remove-Item $tempScript
    Invoke-SSHCommand "cd /home/ubuntu/ai-resume-reader; sudo docker compose exec -T backend python /tmp/create_admin.py"
    Write-Host "✓ Admin created" -ForegroundColor Green
    Write-Host ""

    Write-Host "Step 8: Setting up systemd..." -ForegroundColor Cyan
    Copy-ToServer "$PSScriptRoot\ai-resume-reader.service" "/tmp/ai-resume-reader.service"
    Invoke-SSHCommand "sudo mv /tmp/ai-resume-reader.service /etc/systemd/system/ai-resume-reader.service"
    Invoke-SSHCommand "sudo systemctl daemon-reload"
    Invoke-SSHCommand "sudo systemctl enable ai-resume-reader.service"
    Write-Host "✓ Auto-start enabled" -ForegroundColor Green
    Write-Host ""

    if ($Domain) {
        Write-Host "Step 9: Setting up Nginx..." -ForegroundColor Cyan
        Copy-ToServer "$PSScriptRoot\02-setup-nginx.sh" "/tmp/setup-nginx.sh"
        Invoke-SSHCommand "chmod +x /tmp/setup-nginx.sh"
        $nginxCmd = "sudo DOMAIN='$Domain' BACKEND_SUBDOMAIN='$BackendSubdomain' FRONTEND_SUBDOMAIN='$FrontendSubdomain' /tmp/setup-nginx.sh"
        Invoke-SSHCommand $nginxCmd
        Write-Host "✓ Nginx configured" -ForegroundColor Green
        Write-Host ""
        
        Write-Host "==================================================" -ForegroundColor Yellow
        Write-Host "DNS Configuration Required:" -ForegroundColor Yellow
        Write-Host "  $BackendSubdomain.$Domain  → $ServerIP" -ForegroundColor Cyan
        Write-Host "  $FrontendSubdomain.$Domain → $ServerIP" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "After DNS, run SSL:" -ForegroundColor White
        Write-Host "sudo certbot --nginx -d $BackendSubdomain.$Domain -d $FrontendSubdomain.$Domain" -ForegroundColor Gray
        Write-Host "==================================================" -ForegroundColor Yellow
        Write-Host ""
    }

    Write-Host "==================================================" -ForegroundColor Green
    Write-Host "✓ Deployment Complete!" -ForegroundColor Green
    Write-Host "==================================================" -ForegroundColor Green
    Write-Host ""
    if ($Domain) {
        Write-Host "Frontend: http://$FrontendSubdomain.$Domain" -ForegroundColor Cyan
        Write-Host "Backend:  http://$BackendSubdomain.$Domain/docs" -ForegroundColor Cyan
    } else {
        Write-Host "Frontend: http://$ServerIP:3000" -ForegroundColor Cyan
        Write-Host "Backend:  http://$ServerIP:8000/docs" -ForegroundColor Cyan
    }
    Write-Host ""
    Write-Host "Login: admin / admin123" -ForegroundColor Cyan
    Write-Host "==================================================" -ForegroundColor Green

} catch {
    Write-Host ""
    Write-Host "Deployment Failed: $_" -ForegroundColor Red
    exit 1
}
