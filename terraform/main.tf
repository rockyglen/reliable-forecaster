# terraform/main.tf

# Define the provider - the plugin that talks to AWS
provider "aws" {
  region = var.aws_region
}

# 1. S3 Bucket: Used for DVC remote data and MLflow artifacts
resource "aws_s3_bucket" "ml_artifacts" {
  bucket = "${var.project_name}-artifacts-${random_id.id.hex}"
  
  tags = {
    Name        = "MLOps Artifact Store"
    Environment = "Dev"
    Project     = var.project_name
  }
}

# 2. RDS Instance: Remote metadata store for MLflow
resource "aws_db_instance" "mlflow_db" {
  allocated_storage    = 20
  engine               = "postgres"
  engine_version       = "15"
  instance_class       = "db.t3.micro" # Free tier eligible
  db_name              = "mlflowdb"
  username             = var.db_username
  password             = var.db_password
  parameter_group_name = "default.postgres15"
  skip_final_snapshot  = true
  publicly_accessible  = true # For dev purposes only
}

# Helper to generate a unique ID for the bucket name
resource "random_id" "id" {
  byte_length = 4
}