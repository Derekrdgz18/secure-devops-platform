resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "${var.project_name}-vpc"
  }
}

data "aws_availability_zones" "available" {
  state = "available"
}

locals {
  subnets = {
    public-a = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 1)
      az   = 0
      tier = "public"
    }
    public-b = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 2)
      az   = 1
      tier = "public"
    }
    private-a = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 11)
      az   = 0
      tier = "private"
    }
    private-b = {
      cidr = cidrsubnet(var.vpc_cidr, 8, 12)
      az   = 1
      tier = "private"
    }
  }
}

resource "aws_subnet" "main" {
  for_each = local.subnets

  vpc_id                  = aws_vpc.main.id
  cidr_block              = each.value.cidr
  availability_zone       = data.aws_availability_zones.available.names[each.value.az]
  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-${each.key}"
    Tier = each.value.tier
  }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-igw"
  }
}

resource "aws_route_table" "main" {
  for_each = toset(["public", "private"])

  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${each.key}-rt"
  }
}

resource "aws_route" "public_internet" {
  route_table_id         = aws_route_table.main["public"].id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.main.id
}

resource "aws_route_table_association" "main" {
  for_each = aws_subnet.main

  subnet_id      = each.value.id
  route_table_id = aws_route_table.main[local.subnets[each.key].tier].id
}
