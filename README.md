# OpsPilot — AI-Powered DevOps Assistant

> An end-to-end cloud-native DevOps platform with an AI-powered incident response and troubleshooting assistant built on AWS EKS, Terraform, GitOps (ArgoCD), Prometheus/Grafana, and AWS Bedrock.

---

## Overview

**OpsPilot** combines production-grade DevOps infrastructure with an AI-powered SRE assistant UI ([`projects/aiops-assistant/app.py`](projects/aiops-assistant/app.py)) to accelerate root cause analysis, Kubernetes troubleshooting, CI/CD debugging, and observability:

- **Microservices Architecture:** 7-service e-commerce application with React, Node.js, and PostgreSQL
- **Infrastructure as Code:** Modular Terraform for AWS VPC, EKS, ECR, and ArgoCD
- **CI/CD & GitOps:** GitHub Actions pipelines pushing to Amazon ECR and syncing via ArgoCD + Kustomize
- **Observability:** Prometheus metrics, Grafana dashboards, and CloudWatch Logs
- **AI-Powered DevOps Assistant:** OpsPilot Streamlit UI + AWS Bedrock Agent with Lambda action groups (`fetch_logs`, `fetch_metrics`, `fetch_service_health`)

---

## Repository Structure

```
opspilot/
├── projects/
│   ├── README.md                  # EKS deployment guide
│   ├── boutique-microservices/    # Application services (7 services)
│   ├── Infrastructure/            # Terraform for AWS provisioning
│   └── aiops-assistant/           # OpsPilot UI & Bedrock Agent
├── gitops/
│   ├── argo-cd.yml                # ArgoCD Application manifest
│   ├── kustomization.yml          # Kustomize entry point
│   └── k8s/                       # Kubernetes manifests
└── .github/
    └── workflows/ci.yml           # GitHub Actions CI pipeline
```

---

## Modules & Guides

### Infrastructure & Microservices Deployment
[`projects/README.md`](projects/README.md)

- Docker containers and Docker Compose
- Kubernetes deployments on EKS
- CI/CD pipelines with GitHub Actions
- GitOps automation with ArgoCD
- Infrastructure provisioning with Terraform
- Observability with Prometheus and Grafana

---

### OpsPilot AI Assistant
[`projects/aiops-assistant/README.md`](projects/aiops-assistant/README.md)

- Monitoring and anomaly detection
- Log analysis at scale
- Incident response automation
- DevOps troubleshooting with AWS Bedrock & Local Demo Mode

---

## Bonus Challenge

You'll get access to this entire repository.

But there's a catch.

The repository includes **intentional issues and troubleshooting tasks**.

Why? Because AI has made things easier. But if you want to grow as an engineer, you must learn how to break systems, debug systems, and fix systems.

Once you implement the project:

1. Fork the repository
2. Deploy the system
3. Troubleshoot the issues
4. Share what you learned — and tag me so I know you're building along

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Application | React, Node.js, PostgreSQL |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes (AWS EKS) |
| Infrastructure | Terraform |
| CI/CD | GitHub Actions |
| GitOps | ArgoCD + Kustomize |
| Monitoring | Prometheus + Grafana |
| Log Forwarding | AWS Fluent Bit → CloudWatch |
| AIOps | OpsPilot (Streamlit + AWS Bedrock Agent) |
| AI Assistant | Claude Code + MCP Servers |
