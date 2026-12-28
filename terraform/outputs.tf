output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "vpc_cidr" {
  description = "CIDR block of the VPC"
  value       = aws_vpc.main.cidr_block
}

output "public_subnet_ids" {
  description = "IDs of the public subnets"
  value = {
    for name, subnet in aws_subnet.main :
    name => subnet.id if local.subnets[name].tier == "public"
  }
}

output "private_subnet_ids" {
  description = "IDs of the private subnets"
  value = {
    for name, subnet in aws_subnet.main :
    name => subnet.id if local.subnets[name].tier == "private"
  }
}

output "load_balancer_security_group_id" {
  description = "Security group ID for the load balancer"
  value       = aws_security_group.load_balancer.id
}

output "application_security_group_id" {
  description = "Security group ID for the application"
  value       = aws_security_group.application.id
}

output "application_instance_profile" {
  description = "IAM instance profile for future EC2 workloads"
  value       = aws_iam_instance_profile.application.name
}
