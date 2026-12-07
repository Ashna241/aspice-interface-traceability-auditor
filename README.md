# ASPICE Cross-Tool Interface & Requirement Traceability Auditor (EA ↔ DNG)

An automated Python traceability and test-coverage auditing tool for automotive **ASPICE SYS.3 / SYS.4 / SYS.5** workflows where **Sparx Enterprise Architect (EA)** and **IBM DOORS Next Generation (DNG)** operate without a live OSLC bridge.

## Capabilities
- **Cross-Tool Stitching (`src/run_traceability_audit.py`)**: Joins EA interface exports (`Tagged_DNG_Req_ID`), DNG System Requirements (`DNG_Req_ID`), and DNG SYS.4 Integration Tests (`Verified_Req_ID` + `Target_Interface_Name`).
- **Automated Gap Detection**: Flags orphan EA interfaces, unallocated DNG requirements, broken requirement links, and untested interfaces.
- **Coverage Metrics & Reporting**: Generates a 4-tab color-coded Excel Traceability Matrix (`outputs/ASPICE_SYS4_Traceability_Report.xlsx`) and a feature-level coverage bar chart (`outputs/coverage_dashboard.png`).

## Quickstart
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python src/generate_tool_exports.py
python src/run_traceability_audit.py
