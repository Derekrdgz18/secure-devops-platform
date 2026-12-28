# Secure DevOps Platform Architecture

## Application CI/CD and GitOps

```mermaid
flowchart TD
    Developer[Developer / WSL]
    Repo[GitHub Repository]

    Developer --> Repo

    subgraph CI[GitHub Actions - Application Pipeline]
        Tests[Pytest Automated Tests]
        Build[Docker Image Build]
        Scan[Trivy Vulnerability Scan]
        SBOM[CycloneDX SBOM]
        Gate[Custom Security Gate]
        Approved[Approved Image Artifact]
        Publish[Publish Approved Image]
        Promote[Update Helm Image Tag]

        Tests --> Build --> Scan --> SBOM --> Gate
        Gate -->|Pass on main| Approved
        Approved --> Publish --> Promote
    end

    Repo --> Tests
    Publish --> GHCR[GitHub Container Registry]
    Promote --> Values[GitOps Helm Values in Git]

    subgraph K8S[Local Docker Desktop Kubernetes]
        Argo[Argo CD]
        Helm[Helm Chart]
        Service[ClusterIP Service]
        Pods[Flask API - 3 Replicas]
        Policy[NetworkPolicy]
        Monitor[ServiceMonitor]

        Argo --> Helm
        Helm --> Service
        Helm --> Pods
        Helm --> Policy
        Helm --> Monitor
        Service --> Pods
    end

    Values -->|Automated Sync| Argo
    GHCR -->|Pull Approved Image| Pods

    subgraph Observability[Monitoring Namespace]
        Prometheus[Prometheus]
        Grafana[Grafana]
        Alertmanager[Alertmanager]

        Grafana -->|Query Metrics| Prometheus
        Prometheus -->|Deliver Alerts| Alertmanager
    end

    Monitor -->|Scrape Configuration| Prometheus
    Prometheus -->|Scrape /metrics| Pods

```

## Infrastructure and Configuration Management

```mermaid
flowchart TD
    Repo[GitHub Repository]
    Repo --> TerraformCI[Terraform CI]
    Repo --> AnsibleCI[Ansible CI]
    TerraformCI --> TerraformTests[Mocked AWS Provider Tests]
    TerraformTests --> AWS[AWS Infrastructure Blueprint]
    AnsibleCI --> Container[Disposable Linux Container]
    Container --> Baseline[Security Baseline]
    Baseline --> Idempotency[Idempotency Test]
    Idempotency --> Verify[Security Assertions]
    Verify --> Cleanup[Container Cleanup]
```

## Deployment Scope

- Application deployed on local Kubernetes.
- AWS infrastructure defined and tested but not provisioned.
- Ansible tested using disposable Docker containers.
- External alert notifications are not configured.
- NetworkPolicy enforcement requires further CNI validation.
