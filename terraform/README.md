# AWS Infrastructure as Code

This directory defines a secure AWS network foundation for
the Secure DevOps Platform using Terraform.

## Architecture

- VPC with configurable IPv4 CIDR.
- Two public and two private subnets across two availability zones.
- Internet Gateway and separate public/private route tables.
- Security groups restricting application access to TCP 8000
  from the load balancer security group.
- HTTPS ingress on TCP 443.
- EC2 IAM role and instance profile for AWS Systems Manager.
- Configurable variables and infrastructure outputs.

## Validation

Tested with Terraform 1.17.3.

From the terraform directory:

    terraform init -backend=false -lockfile=readonly
    terraform fmt -check -recursive
    terraform validate
    terraform test

Automated tests use a mocked AWS provider and do not create
real cloud resources or require AWS credentials.

## Continuous Integration

The Terraform CI GitHub Actions workflow automatically checks
formatting, validates configurations, and executes infrastructure
tests when Terraform files change.

## Security and Cost Controls

- Automatic public IP assignment is disabled.
- No public SSH ingress is configured.
- Application ingress is restricted by security group reference.
- Private subnets have no internet default route.
- IAM uses the standard Systems Manager managed policy.
- Terraform state and sensitive variable files are excluded from Git.

## Deployment Status

This infrastructure has been validated locally and through GitHub
Actions, but has not been provisioned in AWS.

Load balancers, compute instances, NAT gateways, and Systems Manager
network endpoints are not provisioned by this configuration.

The application currently runs on local Kubernetes.
