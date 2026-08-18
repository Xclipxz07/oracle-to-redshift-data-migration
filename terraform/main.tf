terraform {
  required_version = ">= 1.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# ==============================================================================
# 1. KMS Encryption Key for Secure Financial Data
# ==============================================================================
resource "aws_kms_key" "migration_kms" {
  description             = "KMS Key for Oracle to Redshift Migration Project"
  deletion_window_in_days = 7
  enable_key_rotation     = true

  tags = {
    Project     = var.project_name
    Environment = var.environment
  }
}

# ==============================================================================
# 2. S3 Staging Lakehouse Bucket
# ==============================================================================
resource "aws_s3_bucket" "staging_bucket" {
  bucket        = "${var.project_name}-staging-${var.environment}"
  force_destroy = true

  tags = {
    Project     = var.project_name
    Environment = var.environment
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "staging_encryption" {
  bucket = aws_s3_bucket.staging_bucket.id

  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = aws_kms_key.migration_kms.arn
      sse_algorithm     = "aws:kms"
    }
  }
}

# ==============================================================================
# 3. IAM Role for Redshift S3 Access
# ==============================================================================
resource "aws_iam_role" "redshift_role" {
  name = "${var.project_name}-redshift-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "redshift.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "redshift_s3_read" {
  role       = aws_iam_role.redshift_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess"
}

# ==============================================================================
# 4. AWS Redshift Cloud Data Warehouse Cluster
# ==============================================================================
resource "aws_redshift_cluster" "redshift_dw" {
  cluster_identifier        = "${var.project_name}-redshift-dw"
  database_name             = "enterprise_dw"
  master_username           = "adminuser"
  master_password           = "SuperSecretPassword123!"
  node_type                 = var.redshift_node_type
  cluster_type              = "multi-node"
  number_of_nodes           = var.redshift_number_of_nodes
  encrypted                 = true
  kms_key_id                = aws_kms_key.migration_kms.arn
  iam_roles                 = [aws_iam_role.redshift_role.arn]
  skip_final_snapshot       = true
  publicly_accessible       = false

  tags = {
    Project     = var.project_name
    Environment = var.environment
  }
}

# ==============================================================================
# 5. AWS Glue Data Catalog & Crawler
# ==============================================================================
resource "aws_glue_catalog_database" "migration_catalog" {
  name = "${var.project_name}_catalog_${var.environment}"
}

resource "aws_glue_crawler" "staging_crawler" {
  database_name = aws_glue_catalog_database.migration_catalog.name
  name          = "${var.project_name}-crawler"
  role          = aws_iam_role.redshift_role.arn

  s3_target {
    path = "s3://${aws_s3_bucket.staging_bucket.bucket}/"
  }
}
