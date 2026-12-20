variable "aws_region" { type = string; default = "ap-south-1" }
variable "project" { type = string; default = "bankcloud360" }
variable "vpc_cidr" { type = string; default = "10.42.0.0/16" }
variable "db_username" { type = string; default = "bankdemo" }
variable "db_password" { type = string; sensitive = true; description = "Set with TF_VAR_db_password or secret manager integration; never commit" }
variable "eks_public_access_cidrs" { type = list(string); description = "Trusted office/VPN public IP ranges for EKS API, never 0.0.0.0/0" }
