# Ansible Configuration Management

This directory provides reusable configuration management
automation for the Secure DevOps Platform.

## Security Baseline

- Dedicated system user and group.
- Disabled interactive login and locked password.
- Restricted application directory permissions.
- Secure application configuration file ownership.
- Jinja2 configuration templates.
- Reusable role variables.

## Test Environment

Ansible manages a disposable Linux Docker container using
the community.docker connection plugin.

The container has no external network connectivity,
published ports, or privileged mode.

## Dependencies

- Ansible Core 2.22.1
- Community Docker 5.4.0
- Inventory Filtering 1.1.5

Install using:

    python -m pip install -r ansible/requirements.txt
    ansible-galaxy collection install --no-deps -r ansible/requirements.yml

## Configuration

From the repository root, create a fresh test container:

    docker run -d --name secure-devops-ansible-node \
      --network none \
      --security-opt no-new-privileges:true \
      python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0 \
      sleep infinity

If the container already exists, reuse it.

Run the configuration playbook:

    ansible-playbook -i ansible/inventory.yml ansible/playbook.yml

Verify security controls:

    ansible-playbook -i ansible/inventory.yml ansible/verify.yml

## Idempotency

The initial local execution completed with five configuration
changes and zero failures.

The second execution completed with zero changes and zero failures.

## Continuous Integration

The Ansible CI workflow automatically creates a managed container,
applies the baseline, verifies idempotency, checks security
requirements, and removes the test container.

## Deployment Scope

This role has been tested locally and through GitHub Actions.
It has not been applied to production hosts or AWS instances.

The Flask application deployment remains managed through
Kubernetes, Helm, and Argo CD.

## Cleanup

To remove the disposable local test container:

    docker rm -f secure-devops-ansible-node
