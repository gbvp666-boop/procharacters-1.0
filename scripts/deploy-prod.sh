#!/bin/bash
# Deploy to production environment

set -e

echo "🚀 Deploying to production..."

# Check environment variables
if [ -z "$DEPLOY_HOST" ] || [ -z "$DEPLOY_USER" ]; then
    echo "❌ Missing deployment credentials"
    exit 1
fi

# Build Docker image
echo "🔨 Building Docker image..."
docker build -t procharacters:latest .

# Push to registry
echo "📤 Pushing to registry..."
docker push procharacters:latest

# Deploy via SSH
echo "🌐 Connecting to production server..."
ssh -i "$DEPLOY_KEY" "$DEPLOY_USER@$DEPLOY_HOST" << 'EOF'
    cd /app/procharacters
    
    # Backup current state
    docker-compose exec -T api pg_dump procharacters > backup-$(date +%Y%m%d-%H%M%S).sql || true
    
    # Deploy new version
    docker pull procharacters:latest
    docker-compose down || true
    docker-compose up -d
    
    # Wait for service to be ready
    sleep 10
    
    # Run smoke tests
    curl -f -H "X-API-Key: $API_KEY" http://localhost:8000/api/v1/health || exit 1
    
    echo "✅ Production deployment complete"
EOF

echo "✅ Production deployment successful"
