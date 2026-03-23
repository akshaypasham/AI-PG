# Resume Builder — DevOps / AI Engineering

## Objective
Generate a polished, ATS-optimized PDF resume targeting DevOps and AI/MLOps engineering roles.

## Inputs
- Candidate name, email, phone, LinkedIn, location
- Work experience per role: company, title, dates, responsibilities, tech stack
- Education details

## Tool
Run: `python tools/build_resume.py`

Output: `.tmp/resume_akshay.pdf`

## Role-specific guidance
- **College/Academic**: Focus on infrastructure deployments, web stack, Linux fundamentals
- **Mastercard**: CI/CD pipelines, config management (Chef), PKI/cert rotation, networking
- **Apple**: Multi-cloud pipeline tooling (Spinnaker), IaC (Ansible), SRE debugging, network reliability
- **UPS (current)**: Cloud-native on GCP/OCP/GKE, GitOps (ArgoCD/Kustomize), security scanning (WizScan, JFrog Xray), observability (Prometheus), secret management (KeyVault) — PLUS AI/MLOps POC with Claude
- Only add AI section to UPS role

## ATS Keywords to include
ArgoCD, Kustomize, Helm, Terraform, GKE, OCP, Kubernetes, Docker, Jenkins, Spinnaker,
Ansible, Chef, Prometheus, Grafana, Azure DevOps, GCP, Linux, Python, Bash,
CI/CD, GitOps, MLOps, WizScan, JFrog Xray, KeyVault, cert rotation, PKI

## Edge Cases
- If weasyprint is not installed: `pip install weasyprint`
- On macOS, may also need: `brew install pango`
- Output goes to `.tmp/resume_akshay.pdf`
