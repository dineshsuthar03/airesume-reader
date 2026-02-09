#!/bin/bash

# Deploy Backend to AWS ECS
# AI Resume Reader

set -e

echo "=========================================="
echo "Deploying Backend to AWS ECS"
echo "=========================================="

# Configuration
AWS_REGION="us-east-1"
AWS_ACCOUNT_ID="<YOUR_AWS_ACCOUNT_ID>"
ECR_REPOSITORY="resume-reader-backend"
ECS_CLUSTER="resume-reader"
ECS_SERVICE="backend"
IMAGE_TAG="latest"

echo "Building Docker image..."
cd ../../backend
docker build -t $ECR_REPOSITORY:$IMAGE_TAG .

echo "Logging in to AWS ECR..."
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

echo "Tagging image..."
docker tag $ECR_REPOSITORY:$IMAGE_TAG $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPOSITORY:$IMAGE_TAG

echo "Pushing image to ECR..."
docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPOSITORY:$IMAGE_TAG

echo "Updating ECS service..."
aws ecs update-service \
    --cluster $ECS_CLUSTER \
    --service $ECS_SERVICE \
    --force-new-deployment \
    --region $AWS_REGION

echo "=========================================="
echo "Backend deployment initiated successfully!"
echo "=========================================="
echo ""
echo "Monitor deployment status:"
echo "aws ecs describe-services --cluster $ECS_CLUSTER --services $ECS_SERVICE --region $AWS_REGION"
