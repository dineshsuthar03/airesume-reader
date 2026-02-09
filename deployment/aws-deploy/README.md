# AWS Deployment Guide for AI Resume Reader

## Prerequisites

1. **AWS EC2 Instance**: Ubuntu 24.04 (Already set up)
2. **SSH Key**: `C:\2026\practice\dinesh_password.pem`
3. **Server IP**: `13.63.31.173`
4. **Domain Name** (Optional): For subdomain setup

## Deployment Options

### Option 1: With Domain Name (Recommended)

Deploy with custom subdomains and SSL:

```powershell
cd C:\2026\practice\ai-resume-reader\deployment\aws-deploy

.\deploy.ps1 `
    -Domain "yourdomain.com" `
    -BackendSubdomain "airesumeapi" `
    -FrontendSubdomain "airesume" `
    -GroqAPIKey "your_groq_api_key_here"
```

**Access URLs:**
- Frontend: `https://airesume.yourdomain.com`
- Backend API: `https://airesumeapi.yourdomain.com`

**DNS Setup Required:**
Add these A records to your DNS provider:
```
airesume.yourdomain.com     → 13.63.31.173
airesumeapi.yourdomain.com  → 13.63.31.173
```

### Option 2: Without Domain (IP-based)

Deploy using IP address only:

```powershell
cd C:\2026\practice\ai-resume-reader\deployment\aws-deploy

.\deploy.ps1 `
    -GroqAPIKey "your_groq_api_key_here"
```

**Access URLs:**
- Frontend: `http://13.63.31.173:3000`
- Backend API: `http://13.63.31.173:8000`

## Manual Deployment Steps

If you prefer manual deployment:

### 1. Install Docker

```bash
ssh -i C:\2026\practice\dinesh_password.pem ubuntu@13.63.31.173

# On server:
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

### 2. Upload Project Files

```powershell
# From Windows
scp -i C:\2026\practice\dinesh_password.pem -r ai-resume-reader ubuntu@13.63.31.173:~/
```

### 3. Deploy Application

```bash
# On server:
cd ~/ai-resume-reader

# Create backend .env file
cat > backend/.env <<EOF
DATABASE_URL=sqlite:///./resume_reader.db
SECRET_KEY=$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
GROQ_API_KEY=your_groq_api_key_here
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=.pdf,.png,.jpg,.jpeg
EOF

# Update frontend API URL (if using domain)
cat > frontend/.env.production <<EOF
VITE_API_URL=https://airesumeapi.yourdomain.com/api/v1
VITE_ENV=production
EOF

# Deploy
docker compose up -d --build
```

### 4. Setup Nginx (Optional - for domains)

```bash
# Install Nginx
sudo apt-get update
sudo apt-get install -y nginx certbot python3-certbot-nginx

# Configure Nginx (see nginx configuration files)

# Setup SSL
sudo certbot --nginx -d airesume.yourdomain.com -d airesumeapi.yourdomain.com
```

## Post-Deployment

### 1. Create Admin User

```bash
ssh -i C:\2026\practice\dinesh_password.pem ubuntu@13.63.31.173

cd ~/ai-resume-reader
docker compose exec backend python -c "
import bcrypt
import sqlite3

password = 'admin123'
hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

conn = sqlite3.connect('resume_reader.db')
cursor = conn.cursor()
cursor.execute('''
INSERT OR REPLACE INTO users (id, username, email, hashed_password, is_active, is_admin)
VALUES (1, 'admin', 'admin@example.com', ?, 1, 1)
''', (hashed,))
conn.commit()
print('Admin user created')
"
```

### 2. Configure LLM in Admin Panel

1. Login with `admin` / `admin123`
2. Go to Admin Panel → System Settings
3. Select "Groq" as provider
4. Enter API key: `your_groq_api_key_here`
5. Save configuration

### 3. Test the Application

- Upload a test resume
- Verify AI extraction works
- Create a test user account
- Test user management features

## Monitoring & Maintenance

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
```

### Restart Services

```bash
docker compose restart
# Or specific service
docker compose restart backend
```

### Update Application

```bash
cd ~/ai-resume-reader
git pull origin main  # If using git
docker compose up -d --build
```

### Backup Database

```bash
docker compose exec backend cp resume_reader.db /tmp/
docker cp ai-resume-reader-backend:/tmp/resume_reader.db ./backup-$(date +%Y%m%d).db
```

## Security Considerations

1. **Firewall Rules**: Ensure AWS Security Group allows:
   - Port 80 (HTTP)
   - Port 443 (HTTPS)
   - Port 22 (SSH - restrict to your IP)
   - Port 3000, 8000 (if not using nginx)

2. **SSL Certificate**: Always use HTTPS in production
   - Let's Encrypt provides free SSL certificates
   - Auto-renewal with certbot

3. **Environment Variables**: Never commit API keys to git
   - Use `.env` files (already in `.gitignore`)

4. **Regular Updates**:
   ```bash
   sudo apt-get update
   sudo apt-get upgrade
   docker compose pull
   docker compose up -d
   ```

## Troubleshooting

### Can't access application
1. Check firewall rules
2. Verify containers are running: `docker compose ps`
3. Check logs: `docker compose logs`

### SSL certificate issues
```bash
sudo certbot renew --dry-run
sudo systemctl reload nginx
```

### Database issues
```bash
# Reset database (WARNING: deletes all data)
docker compose down
rm backend/resume_reader.db
docker compose up -d
# Re-create admin user
```

### Out of disk space
```bash
# Clean up Docker
docker system prune -a
docker volume prune
```

## Support

For issues or questions, check:
- Application logs: `docker compose logs`
- System logs: `sudo journalctl -u docker`
- Nginx logs: `sudo tail -f /var/log/nginx/error.log`
