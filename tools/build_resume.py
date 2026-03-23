"""
build_resume.py
Single-column, ATS-optimized, visually polished resume.
Output: output/resume_sai_akshay_pasham.pdf

Usage:
    python3 tools/build_resume.py
"""

from pathlib import Path
from fpdf import FPDF
from fpdf.enums import XPos, YPos

# ── Candidate ─────────────────────────────────────────────────────────────────
CANDIDATE = {
    "name":     "Sai Akshay Pasham",
    "title":    "Lead DevOps & AI/MLOps Engineer",
    "email":    "spakshay1990@gmail.com",
    "phone":    "(361) 857-9845",
    "linkedin": "linkedin.com/in/akshay-s-bb265215b",
    "location": "Wharton, NJ",
}

SUMMARY = (
    "Lead DevOps and AI/MLOps Engineer with 5+ years of high-volume enterprise experience at Mastercard, "
    "Apple, and UPS - delivering infrastructure at the scale of payment processing, consumer tech, and global "
    "logistics. Expert across AWS and GCP, GitOps (ArgoCD, Kustomize), Kubernetes, OpenShift, and security-first "
    "CI/CD. Consistently operating at elite DORA-tier: multiple daily releases, sub-hour MTTR, and 99.99% "
    "availability SLAs. Currently pioneering AI-augmented deployment operations and MLOps at UPS using the Claude API."
)

SKILLS = [
    ("Cloud & Platforms",      "AWS (EKS, EC2, VPC, IAM, S3, CloudFormation, CloudWatch, CloudTrail, Security Hub, Inspector)  |  GCP  |  GKE  |  OCP / OpenShift  |  Azure DevOps"),
    ("Containers & GitOps",    "Kubernetes  |  Docker  |  ArgoCD  |  Kustomize  |  Helm  |  Spinnaker"),
    ("CI/CD",                  "Jenkins  |  Azure Pipelines  |  GitHub Actions  |  JFrog Artifactory  |  JFrog Xray"),
    ("Infrastructure as Code", "Terraform  |  Ansible  |  Chef  |  CloudFormation"),
    ("Security & Compliance",  "WizScan  |  JFrog Xray  |  AWS Security Hub  |  AWS Inspector  |  Azure Key Vault  |  PKI / Cert Rotation  |  TLS/SSL  |  PCI-DSS"),
    ("Observability",          "Prometheus  |  Grafana  |  AWS CloudWatch  |  PagerDuty  |  ELK Stack"),
    ("Languages & Scripting",  "Python  |  Bash  |  YAML  |  HCL"),
    ("AI / MLOps",             "Claude API (Anthropic)  |  MLOps Pipeline Design  |  LLM-Driven Deployment Automation"),
]

EXPERIENCE = [
    {
        "company":  "UPS",
        "title":    "Lead DevOps Engineer",
        "dates":    "March 2025 - Present",
        "location": "United States",
        "bullets": [
            "Architect and lead cloud-native delivery infrastructure on GCP/GKE and OpenShift (OCP), orchestrating pipelines that support mission-critical logistics operations at global scale.",
            "Spearhead GitOps transformation with ArgoCD and Kustomize across 10+ production clusters, achieving fully declarative, auditable deployments with zero manual intervention and elite-tier release frequency.",
            "Standardize infrastructure provisioning with Terraform and Ansible, collapsing environment spin-up from days to under 30 minutes and enabling self-service delivery across engineering teams.",
            "Enforce zero-trust container security by embedding WizScan and JFrog Xray as hard pipeline gates, blocking vulnerable images across 50+ microservices before reaching any environment.",
            "Architect secrets governance with Azure Key Vault (RBAC, dynamic secret rotation), eliminating hardcoded credentials platform-wide and satisfying enterprise compliance requirements.",
            "Engineer Prometheus and Grafana observability platform with 100+ custom dashboards and SLO-driven alerting, reducing MTTR by 60% and sustaining 99.99% availability across production workloads.",
            "Govern Azure DevOps pipelines and JFrog Artifactory artifact lifecycle across 20+ teams, establishing promotion standards and traceability policies adopted organization-wide.",
        ],
        "ai_bullets": [
            "Designed and built a POC leveraging the Claude API (Anthropic) to automate deployment decision workflows, eliminating manual approval toil and reducing deployment lead time.",
            "Engineered an MLOps pipeline where Claude performs real-time analysis of Prometheus metrics at deploy time, surfacing anomalies and triggering automated rollback recommendations before incidents escalate.",
            "Demonstrated production-viable AI-augmented GitOps: LLM evaluates diff summaries and live telemetry before ArgoCD sync proceeds, adding an intelligent risk layer to the delivery pipeline.",
        ],
    },
    {
        "company":  "Apple",
        "title":    "Sr. DevOps Engineer",
        "dates":    "2023 - February 2025",
        "location": "Cupertino, CA",
        "bullets": [
            "Scaled and operated Spinnaker-based CD platform managing 100+ deployment pipelines, enabling multiple daily releases across 50+ microservices serving millions of concurrent users on AWS and hybrid infrastructure.",
            "Engineered multi-region AWS EKS clusters at 10,000+ RPS, overseeing pod autoscaling, resource quota enforcement, and zero-downtime rolling deployments under sustained peak load.",
            "Authored and maintained Terraform modules for AWS infrastructure (VPC, EKS, EC2, IAM, Route53), enabling repeatable, version-controlled provisioning across all deployment tiers.",
            "Automated provisioning of 250+ AWS EC2 and on-prem nodes with Ansible playbooks, reducing environment setup time by 65% and enforcing configuration parity at scale.",
            "Governed AWS IAM and multi-account AWS Organizations for 50+ engineering teams, enforcing least-privilege access and maintaining a clean audit posture via CloudTrail and AWS Config.",
            "Instrumented AWS CloudWatch with 200+ metric filters and composite alarms, reducing MTTD by 40% and enabling sub-hour incident response across production services.",
            "Championed SRE culture through structured post-mortems and runbook standardization, driving a 45% reduction in repeat incidents quarter-over-quarter.",
        ],
        "ai_bullets": None,
    },
    {
        "company":  "Mastercard",
        "title":    "DevOps Engineer",
        "dates":    "2021 - 2023",
        "location": "O'Fallon, MO",
        "bullets": [
            "Engineered Jenkins CI/CD pipelines across 30+ repositories for PCI-DSS payment systems, automating test gates, security scans, and artifact promotion - accelerating release velocity by 50%.",
            "Managed AWS infrastructure (EC2, VPC, S3, IAM, CloudFormation) supporting payment platforms processing 1,000+ transactions per second at 99.99% uptime.",
            "Built reusable Terraform modules replacing manual CloudFormation workflows, reducing infrastructure change lead time by 40% and enabling consistent environment delivery.",
            "Deployed AWS CloudTrail, Config, and Security Hub for API audit logging, compliance drift detection, and vulnerability monitoring - achieving zero findings across regulatory audits.",
            "Administered Chef configuration management across a fleet of 300+ Linux servers, enforcing security baselines, patch cadences, and eliminating configuration drift at scale.",
            "Designed and automated PKI certificate lifecycle for 500+ certificates, building rotation workflows that eliminated all certificate-expiry production incidents.",
            "Architected PCI-DSS-compliant VPC topology (subnet segmentation, NACLs, security groups) isolating cardholder data environments and satisfying audit requirements.",
        ],
        "ai_bullets": None,
    },
    {
        "company":  "Texas A&M University - Corpus Christi",
        "title":    "Graduate Assistant (GA) - DevOps & Web Infrastructure",
        "dates":    "2018 - 2021",
        "location": "Corpus Christi, TX",
        "bullets": [
            "Served as Graduate Assistant responsible for end-to-end management and uptime of the university's web infrastructure, supporting thousands of students and faculty.",
            "Deployed and maintained Linux web servers (Apache / Nginx) handling DNS configuration, SSL/TLS certificate management, and continuous uptime monitoring for university-facing portals.",
            "Built Bash and cron-driven deployment pipelines to automate application builds and environment releases, establishing foundational CI/CD practices adopted across the team.",
            "Explored and applied Terraform for infrastructure provisioning, developing early IaC proficiency that became a core competency throughout subsequent enterprise roles.",
            "Administered Linux systems end-to-end: user provisioning, package management, process monitoring, and centralized log analysis across server fleet.",
        ],
        "ai_bullets": None,
    },
]

EDUCATION = {
    "degree": "Master of Science, Computer Science",
    "school": "Texas A&M University - Corpus Christi (TAMUCC)",
    "year":   "Graduated 2020",
}

# ── Design tokens ──────────────────────────────────────────────────────────────
NAVY    = (10,  25,  60)
BLUE    = (28,  90, 220)
LBLUE   = (235, 242, 255)
STEEL   = (55,  75, 110)
SMOKE   = (100, 115, 135)
BLACK   = (15,  20,  30)
WHITE   = (255, 255, 255)
RULE    = (210, 218, 235)

LM = 14          # left margin
RM = 14          # right margin
TM = 0           # top margin (header handles it)
PW = 210         # page width
CW = PW - LM - RM  # content width

NL = {"new_x": XPos.LMARGIN, "new_y": YPos.NEXT}
SR = {"new_x": XPos.RIGHT,   "new_y": YPos.TOP}


class ResumePDF(FPDF):

    def header(self): pass
    def footer(self): pass

    def tc(self, r, g, b): self.set_text_color(r, g, b)
    def fc(self, r, g, b): self.set_fill_color(r, g, b)
    def dc(self, r, g, b): self.set_draw_color(r, g, b)

    # ── Section heading ──
    def section_title(self, text):
        self.ln(5)
        y = self.get_y()
        # Left accent bar
        self.fc(*BLUE)
        self.rect(LM, y, 3, 5.5, "F")
        # Title text
        self.set_xy(LM + 5, y)
        self.tc(*NAVY)
        self.set_font("Helvetica", "B", 9)
        self.cell(CW - 5, 5.5, text.upper(), **NL)
        # Full-width rule
        self.dc(*RULE)
        self.set_line_width(0.3)
        self.line(LM, self.get_y(), LM + CW, self.get_y())
        self.ln(3)

    # ── Job header ──
    def job_header(self, company, title, dates, location):
        y = self.get_y()
        # Company pill background
        cw = self.get_string_width(company) + 10
        self.fc(*NAVY)
        self.rect(LM, y, cw, 6, "F")
        self.set_xy(LM + 3, y + 0.5)
        self.tc(*WHITE)
        self.set_font("Helvetica", "B", 9.5)
        self.cell(cw - 3, 5, company, **SR)
        # Dates right-aligned on same line
        self.tc(*SMOKE)
        self.set_font("Helvetica", "", 8)
        self.cell(CW - cw, 6, dates, align="R", **NL)
        # Title + location
        self.set_x(LM)
        self.tc(*BLUE)
        self.set_font("Helvetica", "B", 8.5)
        loc = f"   |   {location}" if location else ""
        self.cell(CW, 5, title + loc, **NL)
        self.ln(1.5)

    # ── Bullet ──
    def bullet(self, text, size=8.5, color=BLACK):
        self.set_x(LM + 4)
        self.tc(*STEEL)
        self.set_font("Helvetica", "", 9)
        self.cell(4, 4.8, "-", **SR)
        self.tc(*color)
        self.set_font("Helvetica", "", size)
        self.multi_cell(CW - 8, 4.5, text, **NL)

    # ── AI block ──
    def ai_block(self, bullets):
        self.ln(2)
        y = self.get_y()
        # Estimate block height
        est = sum(1 + len(b) // 90 for b in bullets)
        h = est * 5 + 10
        # Background + left border
        self.fc(*LBLUE)
        self.rect(LM, y, CW, h, "F")
        self.fc(*BLUE)
        self.rect(LM, y, 2.5, h, "F")
        # Heading
        self.set_xy(LM + 6, y + 2)
        self.tc(*BLUE)
        self.set_font("Helvetica", "B", 8.5)
        self.cell(CW, 5, "AI / MLOps  |  Proof of Concept", **NL)
        self.tc(*BLACK)
        for b in bullets:
            self.bullet(b, size=8.5, color=(20, 40, 90))
        self.ln(1)

    # ── Skills row ──
    def skill_row(self, label, value):
        self.set_x(LM)
        self.tc(*NAVY)
        self.set_font("Helvetica", "B", 8)
        lw = 38
        self.cell(lw, 5, label + ":", **SR)
        self.tc(*SMOKE)
        self.set_font("Helvetica", "", 8)
        self.multi_cell(CW - lw, 5, value, **NL)


# ── Build ─────────────────────────────────────────────────────────────────────
def build():
    pdf = ResumePDF(format="A4")
    pdf.add_page()
    pdf.set_margins(0, 0, 0)
    pdf.set_auto_page_break(auto=True, margin=14)

    c = CANDIDATE

    # ── Header block ──────────────────────────────────────────────────────────
    pdf.fc(*NAVY)
    pdf.rect(0, 0, PW, 34, "F")
    # Name
    pdf.set_xy(LM, 6)
    pdf.tc(*WHITE)
    pdf.set_font("Helvetica", "B", 22)
    pdf.cell(CW, 10, c["name"], **NL)
    # Title
    pdf.set_x(LM)
    pdf.tc(140, 185, 255)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(CW, 6, c["title"], **NL)
    # Contact bar
    pdf.set_x(LM)
    pdf.tc(170, 200, 240)
    pdf.set_font("Helvetica", "", 7.8)
    sep = "   |   "
    contact = c["email"] + sep + c["phone"] + sep + c["linkedin"] + sep + c["location"]
    pdf.cell(CW, 5, contact, **NL)

    pdf.set_y(38)
    pdf.set_left_margin(LM)
    pdf.set_right_margin(RM)

    # ── Summary ───────────────────────────────────────────────────────────────
    pdf.section_title("Professional Summary")
    pdf.set_x(LM)
    pdf.tc(*BLACK)
    pdf.set_font("Helvetica", "", 8.8)
    pdf.multi_cell(CW, 4.8, SUMMARY, **NL)

    # ── Skills ────────────────────────────────────────────────────────────────
    pdf.section_title("Core Competencies")
    for label, value in SKILLS:
        pdf.skill_row(label, value)

    # ── Experience ────────────────────────────────────────────────────────────
    pdf.section_title("Professional Experience")

    for exp in EXPERIENCE:
        pdf.job_header(exp["company"], exp["title"], exp["dates"], exp["location"])
        for b in exp["bullets"]:
            pdf.bullet(b)
        if exp.get("ai_bullets"):
            pdf.ai_block(exp["ai_bullets"])
        pdf.ln(4)

    # ── Education ─────────────────────────────────────────────────────────────
    pdf.section_title("Education")
    e = EDUCATION
    y = pdf.get_y()
    pdf.fc(*NAVY)
    pdf.rect(LM, y, CW, 6, "F")
    pdf.set_xy(LM + 3, y + 0.5)
    pdf.tc(*WHITE)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(120, 5, e["school"], **SR)
    pdf.tc(170, 200, 240)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(CW - 120, 5, e["year"], align="R", **NL)
    pdf.set_x(LM)
    pdf.tc(*BLUE)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(CW, 5.5, e["degree"], **NL)

    return pdf


def main():
    out_dir = Path(__file__).parent.parent / "output"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "resume_sai_akshay_pasham.pdf"
    build().output(str(out))
    print(f"Resume saved: {out}")


if __name__ == "__main__":
    main()
