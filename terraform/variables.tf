variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "eu-west-1"
}

variable "project_name" {
  description = "Name of the migration project"
  type        = string
  default     = "oracle-to-redshift-migration"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "prod"
}

variable "redshift_node_type" {
  description = "Redshift cluster node instance type"
  type        = string
  default     = "ra3.xlplus"
}

variable "redshift_number_of_nodes" {
  description = "Number of compute nodes in the Redshift cluster"
  type        = number
  default     = 2
}
