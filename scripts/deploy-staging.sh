#!/bin/bash
# Deploy to staging environment

set -e

echo "🚀 Deploying to staging..."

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
echo "🌐 Connecting to staging server..."
ssh -i "$DEPLOY_KEY" "$DEPLOY_USER@$DEPLOY_HOST" << 'EOF'
    cd /app/procharacters
    docker pull procharacters:latest
    docker-compose down || true
    docker-compose up -d
    docker-compose exec -T api python -m pytest tests/ -q
    echo "✅ Staging deployment complete"
EOF

echo "✅ Staging deployment successful"
