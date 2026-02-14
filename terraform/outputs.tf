# terraform/outputs.tf

output "s3_bucket_name" {
  value       = aws_s3_bucket.ml_artifacts.bucket
  description = "The name of the S3 bucket created for artifacts"
}

output "rds_endpoint" {
  value       = aws_db_instance.mlflow_db.endpoint
  description = "The connection endpoint for the MLflow database"
}