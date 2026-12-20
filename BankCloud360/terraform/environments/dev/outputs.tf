output "vpc_id" { value = aws_vpc.main.id }
output "eks_cluster_name" { value = aws_eks_cluster.main.name }
output "rds_endpoint" { value = aws_db_instance.main.address }
output "private_subnet_ids" { value = aws_subnet.private[*].id }
