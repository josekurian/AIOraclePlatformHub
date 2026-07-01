from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = "AIOraclePlatformHub_Phase2_Project_Expansion_Implementation_Plan.docx"


BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(11, 37, 69)
GRAY = RGBColor(89, 89, 89)
LIGHT_GRAY = "F2F4F7"
CALLOUT = "F4F6F9"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_width(table, widths):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.insert(0, tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.tcW
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(widths[idx]))
            tc_w.set(qn("w:type"), "dxa")
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)


def set_font(run, size=None, color=None, bold=None, italic=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def style_doc(doc):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)

    header = section.header.paragraphs[0]
    header.text = "AIOraclePlatformHub | Phase 2 Expansion"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(header.runs[0], 9, GRAY)
    footer = section.footer.paragraphs[0]
    footer.text = "Oracle enterprise architecture implementation plan"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(footer.runs[0], 9, GRAY)


def p(doc, text="", bold_prefix=None):
    para = doc.add_paragraph()
    if bold_prefix and text.startswith(bold_prefix):
        r = para.add_run(bold_prefix)
        set_font(r, bold=True)
        r2 = para.add_run(text[len(bold_prefix):])
        set_font(r2)
    else:
        r = para.add_run(text)
        set_font(r)
    return para


def bullet(doc, text):
    para = doc.add_paragraph(style="List Bullet")
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.line_spacing = 1.167
    set_font(para.add_run(text))
    return para


def numbered(doc, text):
    para = doc.add_paragraph(style="List Number")
    para.paragraph_format.space_after = Pt(4)
    para.paragraph_format.line_spacing = 1.167
    set_font(para.add_run(text))
    return para


def add_heading(doc, text, level=1):
    return doc.add_heading(text, level=level)


def add_callout(doc, title, body):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    set_table_width(table, [9360])
    cell = table.cell(0, 0)
    set_cell_shading(cell, CALLOUT)
    para = cell.paragraphs[0]
    para.paragraph_format.space_after = Pt(4)
    r = para.add_run(title)
    set_font(r, 11, INK, True)
    para2 = cell.add_paragraph()
    para2.paragraph_format.space_after = Pt(0)
    set_font(para2.add_run(body), 10.5)
    doc.add_paragraph()


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        set_cell_shading(cell, LIGHT_GRAY)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(para.add_run(h), 10, INK, True)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            para = cells[i].paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT if len(str(val)) > 18 else WD_ALIGN_PARAGRAPH.CENTER
            set_font(para.add_run(str(val)), 9.5)
    set_table_width(table, widths)
    doc.add_paragraph()
    return table


def build():
    doc = Document()
    style_doc(doc)

    title = doc.add_paragraph()
    title.paragraph_format.space_before = Pt(16)
    title.paragraph_format.space_after = Pt(4)
    r = title.add_run("AIOraclePlatformHub Phase 2 Project Expansion Implementation Plan")
    set_font(r, 23, RGBColor(0, 0, 0), True)

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    set_font(subtitle.add_run("Supervisor-agent operating model for optimization, defect correction, security, compliance, live monitoring, and EBS/Fusion parallel-run synchronization"), 13, GRAY)

    for label, value in [
        ("Prepared for", "Oracle Enterprise Architecture and Implementation Leadership"),
        ("Prepared by", "Oracle Enterprise Architect AI Supervisor Planning Agent"),
        ("Date", "June 23, 2026"),
        ("Project", "AIOraclePlatformHub"),
        ("Status", "Phase 2 expansion planning baseline"),
    ]:
        para = doc.add_paragraph()
        para.paragraph_format.space_after = Pt(2)
        set_font(para.add_run(f"{label}: "), 11, RGBColor(0, 0, 0), True)
        set_font(para.add_run(value), 11)

    add_callout(
        doc,
        "Executive Decision",
        "Establish an AI Supervisor Agent as the governed control plane for project optimization. The Supervisor Agent coordinates specialist agents, verifies evidence, routes approvals, corrects defects, and prepares production operations for Oracle EBS and Fusion Applications parallel runs."
    )

    add_heading(doc, "1. Executive Summary")
    p(doc, "Phase 2 expands AIOraclePlatformHub from a strong orchestration baseline into a production-oriented implementation program. The current project already includes request intake, workflow state, adapter governance, audit events, readiness reporting, metrics, tool registry, customer registry, and enterprise views. The next phase should add supervised multi-agent delivery, live production monitoring, security/compliance enforcement, Oracle EBS and Fusion data synchronization, and controlled feature expansion.")
    p(doc, "The implementation model uses one AI Supervisor Agent to coordinate specialized AI agents. Each specialist agent owns a defined workstream, produces evidence-backed outputs, and is constrained by the hub's identity, policy, audit, approval, and tool authorization boundaries.")

    add_heading(doc, "2. Phase 2 Objectives")
    for item in [
        "Create a production-grade AI Supervisor Agent that manages delivery agents, validation agents, and operations agents.",
        "Optimize and fix project errors using a governed defect triage, remediation, testing, and release workflow.",
        "Add security and compliance capabilities for identity, tenant isolation, audit, privacy, approval, segregation of duties, and regulatory reporting.",
        "Implement live monitoring for application health, workflow SLAs, model/tool costs, latency, failures, retries, approvals, and customer impact.",
        "Support Oracle EBS and Fusion Applications synchronization for parallel runs, reconciliation, exception handling, and cutover readiness.",
        "Expand the platform with reusable Oracle implementation agents and workflows for large enterprise programs.",
    ]:
        bullet(doc, item)

    add_heading(doc, "3. Target Supervisor-Agent Architecture")
    p(doc, "The AI Supervisor Agent operates inside the AIOraclePlatformHub control plane. It does not bypass the hub. All tool calls, code updates, data synchronization actions, and Oracle application operations pass through existing policy, approval, audit, and tool authorization controls.")
    add_table(
        doc,
        ["Agent", "Primary Responsibility", "Required Evidence"],
        [
            ("AI Supervisor Agent", "Plans work, assigns specialist agents, validates outputs, escalates risks, and approves release readiness recommendations.", "Agent run ledger, decision log, risk register, release recommendation."),
            ("Code Quality Agent", "Scans code, tests, dependencies, APIs, typing, runtime errors, and regression risks.", "Defect backlog, pull-request checklist, test report."),
            ("Architecture Agent", "Keeps implementations aligned with target architecture, service contracts, tool registry, and product-family roadmap.", "Architecture decision records and contract impact notes."),
            ("Security & Compliance Agent", "Enforces tenant isolation, IAM, privacy, audit, SoD, approval, prompt-injection, and data-residency controls.", "Control matrix, security findings, audit evidence."),
            ("Oracle Integration Agent", "Designs OIC, EBS, Fusion, API, event, and batch integration patterns.", "Interface catalog, mapping specs, retry and rollback design."),
            ("Data Synchronization Agent", "Owns EBS-to-Fusion data mapping, CDC, reconciliation, exception queues, and parallel-run validation.", "Data mapping workbook, reconciliation report, exception report."),
            ("Production Monitoring Agent", "Monitors availability, workflow SLA, latency, errors, model/tool cost, queue depth, retries, and customer impact.", "Dashboards, alerts, incident runbooks."),
            ("Testing & Evaluation Agent", "Builds unit, integration, contract, eval, performance, security, and migration test suites.", "Test coverage report, eval results, release gate status."),
        ],
        [1900, 5150, 2310],
    )

    add_heading(doc, "4. AI Workflow Operating Model")
    for item in [
        "Intake: Supervisor Agent receives implementation objectives, production issues, feature requests, compliance obligations, and Oracle synchronization requirements.",
        "Classify: requests are tagged by product family, tenant impact, data sensitivity, read/write risk, and required approvals.",
        "Plan: Supervisor Agent decomposes work into agent tasks with acceptance criteria, dependencies, evidence requirements, and rollback expectations.",
        "Execute: specialist agents perform code analysis, design, test creation, workflow drafting, data mapping, monitoring setup, and compliance checks.",
        "Validate: Testing & Evaluation Agent and Security & Compliance Agent verify work before release recommendation.",
        "Approve: high-impact, write-capable, production, or regulated changes require human approval through the hub approval router.",
        "Operate: Production Monitoring Agent watches live behavior, creates incidents, and routes remediation work back to the Supervisor Agent.",
    ]:
        numbered(doc, item)

    add_heading(doc, "5. Phased Implementation Plan")
    add_table(
        doc,
        ["Phase", "Duration", "Scope", "Exit Criteria"],
        [
            ("2A", "Weeks 1-2", "Supervisor Agent design, agent registry updates, role definitions, operating model, backlog structure, and release gates.", "Agent roster approved; governance boundaries documented; backlog created."),
            ("2B", "Weeks 3-5", "Automated defect discovery, test expansion, dependency checks, API contract validation, and code remediation workflow.", "Critical defects triaged; baseline tests pass; regression gates active."),
            ("2C", "Weeks 5-8", "Security and compliance implementation for IAM, tenancy, audit, approvals, privacy, SoD, data residency, prompt-injection defense, and tool authorization.", "Control matrix implemented; security tests pass; audit evidence produced."),
            ("2D", "Weeks 7-10", "Live monitoring, dashboards, incident routing, alert rules, OpenTelemetry export, SLA/cost dashboards, and dead-letter replay operations.", "Production monitoring dashboards active; incident runbooks validated."),
            ("2E", "Weeks 9-14", "EBS and Fusion synchronization for master data, transactional data, CDC, reconciliation, exception handling, and parallel-run reporting.", "Parallel-run reconciliation meets tolerance; exceptions routed and resolved."),
            ("2F", "Weeks 12-16", "Feature expansion agents and workflows for Oracle implementation programs, marketplace publishing, template learning, and control tower integration.", "Reusable workflows published; release readiness approved."),
        ],
        [900, 1150, 4550, 2760],
    )

    add_heading(doc, "6. EBS and Fusion Applications Parallel-Run Synchronization")
    p(doc, "Parallel runs must prove that EBS and Fusion Applications produce consistent operational outcomes before cutover. The hub should coordinate read-only extraction, transformation, validation, reconciliation, exception management, and approval-gated writeback only where explicitly authorized.")
    for item in [
        "Scope domains: suppliers, customers, chart of accounts, employees, positions, payroll balances, inventory items, purchase orders, invoices, journals, projects, assets, and open transactions.",
        "Synchronization patterns: OIC APIs for Fusion, EBS APIs/interfaces where available, CDC or scheduled extract for high-volume data, and AIDP staging for reconciliation and lineage.",
        "Controls: source-of-truth designation, mapping ownership, data-quality rules, validation thresholds, duplicate detection, SoD checks, encryption, masking, and regional residency enforcement.",
        "Parallel-run outputs: daily reconciliation scorecard, unmatched records, value variances, status mismatches, timing differences, blocked records, and cutover readiness recommendation.",
        "Exception workflow: classify exception, assign owner, propose fix, approve remediation, reprocess, verify, and close with audit evidence.",
    ]:
        bullet(doc, item)

    add_heading(doc, "7. Production Live Monitoring")
    add_table(
        doc,
        ["Monitoring Area", "Signals", "Action"],
        [
            ("Platform Health", "API uptime, queue depth, worker health, database latency, event bus errors, dead-letter count.", "Alert operations agent and create incident workflow."),
            ("Workflow SLA", "Elapsed time by workflow, approval wait time, retry count, blocked state, customer impact.", "Escalate to Supervisor Agent for remediation or approval routing."),
            ("AI Runtime", "Model usage, token cost, latency, tool-call success, refusal/denial rate, eval score drift.", "Route optimization task to Code Quality and Testing agents."),
            ("Security", "Policy denials, privileged action attempts, sensitive-output blocks, tenant boundary violations, prompt-injection flags.", "Open security incident and require compliance review."),
            ("Oracle Sync", "Extract lag, failed interfaces, reconciliation variance, duplicate rate, exception backlog, reprocess success.", "Route to Data Synchronization and Oracle Integration agents."),
        ],
        [1800, 4300, 3260],
    )

    add_heading(doc, "8. Security and Compliance Requirements")
    for item in [
        "Identity and access: enforce tenant, user, role, environment, product entitlement, delegation, and privileged-action checks on every request.",
        "Segregation of duties: prevent the same actor or agent from proposing, approving, and executing high-impact financial, payroll, or supplier changes.",
        "Auditability: write immutable, correlation-aware audit events for classification, policy decisions, approvals, tool calls, data access, and final response synthesis.",
        "Privacy and residency: classify sensitive outputs, mask or tokenize protected data, enforce regional storage, and block unauthorized cross-tenant memory sharing.",
        "Prompt and tool security: treat external tool outputs as untrusted, defend against prompt injection, require tool metadata for side effects, and gate write operations.",
        "Compliance reporting: produce evidence packages mapped to SOX, SOC 2, ISO 27001, GDPR, HIPAA where applicable, and Oracle customer control requirements.",
    ]:
        bullet(doc, item)

    add_heading(doc, "9. Feature Expansion Backlog")
    add_table(
        doc,
        ["Feature", "Owner Agent", "Priority"],
        [
            ("Supervisor Agent run ledger and task assignment API", "AI Supervisor Agent", "P0"),
            ("Automated error triage and remediation workflow", "Code Quality Agent", "P0"),
            ("Security control matrix and compliance evidence package", "Security & Compliance Agent", "P0"),
            ("OpenTelemetry export and live production dashboard", "Production Monitoring Agent", "P0"),
            ("EBS/Fusion mapping, reconciliation, and exception workflow", "Data Synchronization Agent", "P0"),
            ("Oracle implementation workflow marketplace listings", "Architecture Agent", "P1"),
            ("Reusable AI workflows for HCM, ERP, SCM, EPM, CX programs", "Oracle Integration Agent", "P1"),
            ("Eval datasets and release-quality gates", "Testing & Evaluation Agent", "P1"),
        ],
        [4100, 3150, 2110],
    )

    add_heading(doc, "10. Release Gates and Success Metrics")
    for item in [
        "No critical or high open defects without an approved mitigation and owner.",
        "All write-capable workflows require security and rule decisions before execution.",
        "Contract, integration, security, and eval tests pass in the release pipeline.",
        "Production monitoring covers platform, AI runtime, security, and Oracle synchronization signals.",
        "Parallel-run reconciliation reaches agreed tolerance by business domain and period close cycle.",
        "Audit evidence is complete enough for internal review, customer review, and compliance attestation.",
        "Supervisor Agent can produce a release readiness recommendation with linked evidence.",
    ]:
        bullet(doc, item)

    add_heading(doc, "11. Immediate Next Steps")
    for item in [
        "Approve the Phase 2 agent roster and designate human owners for each agent domain.",
        "Create the Supervisor Agent backlog with P0 tasks for defect correction, security controls, monitoring, and EBS/Fusion synchronization.",
        "Define Oracle EBS and Fusion source-of-truth rules, reconciliation thresholds, and parallel-run reporting cadence.",
        "Implement production monitoring dashboards and incident-routing workflows before enabling production write actions.",
        "Schedule the first release-readiness review after Phase 2B and the first parallel-run readiness review after Phase 2E.",
    ]:
        bullet(doc, item)

    doc.save(OUT)


if __name__ == "__main__":
    build()
