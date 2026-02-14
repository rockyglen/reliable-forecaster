# terraform/variables.tf

variable "aws_region" {
  description = "The AWS region to deploy in"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "reliable-forecaster"
}

variable "db_username" {
  description = "Username for the RDS instance"
  type        = string
  default     = "mlflow_admin"
}

variable "db_password" {
  description = "Password for the RDS instance"
  type        = string
  sensitive   = true # This hides the password from terminal logs
}