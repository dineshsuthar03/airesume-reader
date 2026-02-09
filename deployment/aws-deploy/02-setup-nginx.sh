#!/bin/bash
# Setup Nginx as reverse proxy with subdomains

set -e

# Get domain from environment or use default
DOMAIN=${DOMAIN:-"example.com"}
BACKEND_SUBDOMAIN=${BACKEND_SUBDOMAIN:-"airesumeapi"}
FRONTEND_SUBDOMAIN=${FRONTEND_SUBDOMAIN:-"airesume"}

echo "=================================================="
echo "Setting up Nginx for:"
echo "Backend:  $BACKEND_SUBDOMAIN.$DOMAIN"
echo "Frontend: $FRONTEND_SUBDOMAIN.$DOMAIN"
echo "=================================================="

# Install Nginx
echo "Installing Nginx..."
sudo apt-get update
sudo apt-get install -y nginx certbot python3-certbot-nginx

# Create Nginx configuration for backend
echo "Creating Nginx configuration for backend..."
sudo tee /etc/nginx/sites-available/$BACKEND_SUBDOMAIN.$DOMAIN > /dev/null <<EOF
server {
    listen 80;
    server_name $BACKEND_SUBDOMAIN.$DOMAIN;

    # Increase timeouts for LLM processing
    proxy_connect_timeout 300s;
    proxy_send_timeout 300s;
    proxy_read_timeout 300s;
    send_timeout 300s;

    # Increase buffer sizes
    client_max_body_size 20M;
    proxy_buffer_size 128k;
    proxy_buffers 4 256k;
    proxy_busy_buffers_size 256k;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
    }
}
EOF

# Create Nginx configuration for frontend
echo "Creating Nginx configuration for frontend..."
sudo tee /etc/nginx/sites-available/$FRONTEND_SUBDOMAIN.$DOMAIN > /dev/null <<EOF
server {
    listen 80;
    server_name $FRONTEND_SUBDOMAIN.$DOMAIN;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_cache_bypass \$http_upgrade;
    }
}
EOF

# Enable sites
echo "Enabling Nginx sites..."
sudo ln -sf /etc/nginx/sites-available/$BACKEND_SUBDOMAIN.$DOMAIN /etc/nginx/sites-enabled/
sudo ln -sf /etc/nginx/sites-available/$FRONTEND_SUBDOMAIN.$DOMAIN /etc/nginx/sites-enabled/

# Remove default site
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
echo "Testing Nginx configuration..."
sudo nginx -t

# Reload Nginx
echo "Reloading Nginx..."
sudo systemctl reload nginx

echo "=================================================="
echo "Nginx setup completed!"
echo ""
echo "Next steps:"
echo "1. Point DNS A records:"
echo "   $BACKEND_SUBDOMAIN.$DOMAIN  → Your server IP"
echo "   $FRONTEND_SUBDOMAIN.$DOMAIN → Your server IP"
echo ""
echo "2. Run SSL setup:"
echo "   sudo certbot --nginx -d $BACKEND_SUBDOMAIN.$DOMAIN -d $FRONTEND_SUBDOMAIN.$DOMAIN"
echo "=================================================="
