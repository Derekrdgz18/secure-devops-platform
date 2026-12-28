# Secure DevOps Platform

An end-to-end DevSecOps portfolio project demonstrating secure
application delivery, container orchestration, GitOps,
observability, Infrastructure as Code, and configuration management.

## Project Overview

The platform implements a Python Flask REST API with an automated
delivery pipeline that tests, builds, scans, publishes, and promotes
approved container images for deployment to Kubernetes.

The project also includes independently tested Terraform AWS
infrastructure definitions and Ansible configuration management.

## Architecture

[View the architecture diagrams](docs/architecture.md)

## Technology Stack

| Component | Technology |
|---|---|
| Application | Python, Flask, Gunicorn |
| Testing | Pytest |
| Containerization | Docker |
| Orchestration | Kubernetes |
| CI/CD | GitHub Actions |
| Container security | Trivy, custom security gate |
| Software inventory | CycloneDX SBOM |
| Container registry | GitHub Container Registry |
| GitOps | Helm, Argo CD |
| Observability | Prometheus, Grafana, Alertmanager |
| Infrastructure as Code | Terraform, AWS |
| Configuration management | Ansible |

## Automated Application Delivery

1. Run Python application and security gate tests.
2. Build the Docker container image.
3. Scan the image with Trivy.
4. Generate a CycloneDX SBOM.
5. Evaluate findings using the custom security gate.
6. Publish the approved image to GHCR using its Git commit SHA.
7. Automatically update the Helm image tag in Git.
8. Synchronize the approved deployment through Argo CD.

The pipeline publishes the previously approved image artifact
rather than rebuilding an unverified container.

Stale image promotions are skipped when newer commits are detected.

## Kubernetes

- Three application replicas in the GitOps deployment.
- ClusterIP service.
- Readiness and liveness probes.
- CPU and memory resource controls.
- Non-root execution and restricted privileges.
- NetworkPolicy configuration.
- Restricted Argo CD AppProject.
- Automated synchronization and self-healing.

Automatic pruning is disabled in the local GitOps configuration.

## API Endpoints

| Endpoint | Purpose |
|---|---|
| / | Application information |
| /health | Application health |
| /assets | Simulated cloud asset inventory |
| /metrics | Prometheus application metrics |

## Observability

The monitoring stack provides:

- Application request and HTTP status metrics.
- Request duration and P95 latency monitoring.
- Kubernetes resource monitoring.
- Grafana dashboards.
- Alerts for unavailable targets, replica mismatches, and elevated
  HTTP 5xx error rates.

Synthetic alert delivery from Prometheus to Alertmanager was
successfully validated.

[Monitoring installation and troubleshooting](monitoring/README.md)

## Infrastructure as Code

Terraform defines an AWS network foundation with:

- Configurable VPC.
- Public and private subnets across two availability zones.
- Internet Gateway and route tables.
- Security groups.
- EC2 IAM role and instance profile.
- Reusable variables and outputs.

Automated tests use a mocked AWS provider and run both locally
and in GitHub Actions.

[Terraform documentation](terraform/README.md)

## Configuration Management

Ansible implements a reusable application security baseline:

- Dedicated non-login system account.
- Locked service account password.
- Restricted filesystem permissions.
- Jinja2 application configuration templates.
- Automated security assertions.
- Idempotency testing.

The configuration was validated against disposable Linux
containers locally and in GitHub Actions.

[Ansible documentation](ansible/README.md)

## Validation Results

| Validation | Result |
|---|---|
| Python automated tests | Passed |
| Docker build and security gate | Passed |
| GHCR publication and GitOps promotion | Passed |
| Helm validation | Passed |
| Argo CD synchronization | Passed |
| Application metrics and synthetic alert delivery | Passed |
| Terraform infrastructure tests | 2 passed, 0 failed |
| Terraform CI | Passed |
| Ansible configuration and security verification | Passed |
| Ansible idempotency | 0 changes on second execution |
| Ansible CI | Passed |

## Security Findings and Limitations

The initial Trivy investigation identified 49 HIGH and
0 CRITICAL findings. Of the HIGH findings, 48 involved Debian
packages for which no fixed versions were reported.

A setuptools finding (CVE-2025-47273) was investigated.
The inspected image contained pip metadata referencing setuptools,
but the full affected package and vulnerable file were not found.

The finding was assessed as not affected for that inspected image.
This assessment must be revalidated when the image changes.
The project does not claim to be vulnerability-free.

NetworkPolicy was configured, but cross-namespace traffic remained
accessible during local testing. Enforcement requires further
validation with a compatible Kubernetes CNI.

Some Docker Desktop control-plane metrics targets were unavailable.
These monitoring coverage limitations remain documented.

External Alertmanager notification destinations are not configured.

## Deployment Scope

The application has been deployed and tested on local Docker Desktop
Kubernetes using WSL.

AWS infrastructure is defined and tested but has not been provisioned.
Ansible roles have been tested against disposable containers,
not production servers or AWS instances.

## Author

Derek Rodriguez

Cloud administration, networking, cybersecurity, and DevOps
engineering portfolio project.
