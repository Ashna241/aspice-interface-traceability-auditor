import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from openpyxl.styles import PatternFill, Font

def run_audit():
    data_dir = Path("data")
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)

    reqs = pd.read_csv(data_dir / "dng_sys_requirements.csv")
    interfaces = pd.read_csv(data_dir / "ea_interfaces_export.csv")
    tests = pd.read_csv(data_dir / "dng_sys_integration_tests.csv")

    reqs["DNG_Req_ID"] = reqs["DNG_Req_ID"].astype(str).str.strip()
    interfaces["Tagged_DNG_Req_ID"] = interfaces["Tagged_DNG_Req_ID"].fillna("").astype(str).str.strip()
    interfaces["Interface_Name"] = interfaces["Interface_Name"].astype(str).str.strip()
    tests["Verified_Req_ID"] = tests["Verified_Req_ID"].astype(str).str.strip()
    tests["Target_Interface_Name"] = tests["Target_Interface_Name"].astype(str).str.strip()

    # 1. Interface-level traceability (EA <-> DNG)
    if_merged = interfaces.merge(
        reqs, left_on="Tagged_DNG_Req_ID", right_on="DNG_Req_ID", how="left"
    )

    if_test_stats = (
        tests.groupby("Target_Interface_Name")
        .agg(
            Linked_Test_Count=("Test_Case_ID", "count"),
            Test_Case_IDs=("Test_Case_ID", lambda s: ", ".join(s)),
            Passed_Count=("Execution_Status", lambda s: (s == "Passed").sum()),
            Failed_Count=("Execution_Status", lambda s: (s == "Failed").sum()),
        )
        .reset_index()
    )

    if_matrix = if_merged.merge(
        if_test_stats, left_on="Interface_Name", right_on="Target_Interface_Name", how="left"
    )
    if_matrix["Linked_Test_Count"] = if_matrix["Linked_Test_Count"].fillna(0).astype(int)
    if_matrix["Passed_Count"] = if_matrix["Passed_Count"].fillna(0).astype(int)
    if_matrix["Failed_Count"] = if_matrix["Failed_Count"].fillna(0).astype(int)
    if_matrix["Test_Case_IDs"] = if_matrix["Test_Case_IDs"].fillna("NONE")

    def classify_interface_status(row):
        if row["Tagged_DNG_Req_ID"] == "":
            return "GAP: Orphan EA Interface (No DNG Req)"
        if pd.isna(row["DNG_Req_ID"]):
            return "ERROR: Broken DNG Req Link"
        if row["Linked_Test_Count"] == 0:
            return "GAP: Missing SYS.4 Integration Test"
        if row["Failed_Count"] > 0:
            return "ALERT: Test Execution Failed"
        if row["Passed_Count"] < row["Linked_Test_Count"]:
            return "PENDING: Test Not Yet Executed"
        return "COVERED & PASSED"

    if_matrix["Traceability_Status"] = if_matrix.apply(classify_interface_status, axis=1)

    # 2. Requirement-level traceability (DNG SYS.2)
    req_if_stats = (
        interfaces.groupby("Tagged_DNG_Req_ID")
        .agg(
            Allocated_EA_Interfaces=("EA_Interface_ID", lambda s: ", ".join(s)),
            Interface_Count=("EA_Interface_ID", "count"),
        )
        .reset_index()
    )

    req_test_stats = (
        tests.groupby("Verified_Req_ID")
        .agg(
            Linked_SYS4_Tests=("Test_Case_ID", lambda s: ", ".join(s)),
            SYS4_Test_Count=("Test_Case_ID", "count"),
            Tests_Passed=("Execution_Status", lambda s: (s == "Passed").sum()),
        )
        .reset_index()
    )

    req_matrix = (
        reqs.merge(req_if_stats, left_on="DNG_Req_ID", right_on="Tagged_DNG_Req_ID", how="left")
        .merge(req_test_stats, left_on="DNG_Req_ID", right_on="Verified_Req_ID", how="left")
    )
    req_matrix["Interface_Count"] = req_matrix["Interface_Count"].fillna(0).astype(int)
    req_matrix["SYS4_Test_Count"] = req_matrix["SYS4_Test_Count"].fillna(0).astype(int)
    req_matrix["Tests_Passed"] = req_matrix["Tests_Passed"].fillna(0).astype(int)
    req_matrix["Allocated_EA_Interfaces"] = req_matrix["Allocated_EA_Interfaces"].fillna("UNALLOCATED")
    req_matrix["Linked_SYS4_Tests"] = req_matrix["Linked_SYS4_Tests"].fillna("NONE")

    def classify_req_status(row):
        if row["Interface_Count"] == 0:
            return "GAP: Not Allocated to EA Interface"
        if row["SYS4_Test_Count"] == 0:
            return "GAP: No SYS.4 Integration Test"
        if row["Tests_Passed"] < row["SYS4_Test_Count"]:
            return "INCOMPLETE: Failing or Pending Tests"
        return "FULLY TRACED & VERIFIED"

    req_matrix["Requirement_Coverage_Status"] = req_matrix.apply(classify_req_status, axis=1)

    # 3. Feature-level coverage summary
    feature_summary = (
        req_matrix.groupby("Feature_Module")
        .agg(
            Total_DNG_Reqs=("DNG_Req_ID", "count"),
            Reqs_With_EA_Interface=("Interface_Count", lambda s: (s > 0).sum()),
            Reqs_With_SYS4_Test=("SYS4_Test_Count", lambda s: (s > 0).sum()),
            Total_SYS4_Tests=("SYS4_Test_Count", "sum"),
            Total_Tests_Passed=("Tests_Passed", "sum"),
        )
        .reset_index()
    )
    feature_summary["Interface_Allocation_Pct"] = (
        (feature_summary["Reqs_With_EA_Interface"] / feature_summary["Total_DNG_Reqs"]) * 100
    ).round(1)
    feature_summary["Test_Case_Coverage_Pct"] = (
        (feature_summary["Reqs_With_SYS4_Test"] / feature_summary["Total_DNG_Reqs"]) * 100
    ).round(1)

    total_ifs = len(if_matrix)
    covered_ifs = (if_matrix["Linked_Test_Count"] > 0).sum()
    total_reqs = len(req_matrix)
    covered_reqs = (req_matrix["SYS4_Test_Count"] > 0).sum()

    print("\n=== ASPICE SYS.3 / SYS.4 CROSS-TOOL TRACEABILITY AUDIT ===")
    print(f"Total EA Interfaces:         {total_ifs} | Covered by SYS.4 Tests: {covered_ifs} ({covered_ifs/total_ifs*100:.1f}%)")
    print(f"Total DNG Sys Requirements:  {total_reqs} | Covered by SYS.4 Tests: {covered_reqs} ({covered_reqs/total_reqs*100:.1f}%)")
    print("\n--- Feature Coverage Breakdown ---")
    print(feature_summary[["Feature_Module", "Total_DNG_Reqs", "Interface_Allocation_Pct", "Test_Case_Coverage_Pct"]].to_string(index=False))

    # 4. Generate coverage bar chart
    x = range(len(feature_summary))
    width = 0.36
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.bar([i - width/2 for i in x], feature_summary["Interface_Allocation_Pct"], width, label="EA Interface Allocation (%)", color="#1f77b4")
    ax.bar([i + width/2 for i in x], feature_summary["Test_Case_Coverage_Pct"], width, label="SYS.4 Test Coverage (%)", color="#2ca02c")
    ax.set_ylabel("Coverage (%)")
    ax.set_title("DNG Requirements to EA Interfaces & SYS.4 Test Coverage by Feature")
    ax.set_xticks(list(x))
    ax.set_xticklabels(feature_summary["Feature_Module"])
    ax.set_ylim(0, 115)
    ax.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "coverage_dashboard.png", dpi=150)
    plt.close()

    # 5. Export multi-tab color-coded Excel workbook
    gaps_df = pd.concat([
        if_matrix[if_matrix["Traceability_Status"] != "COVERED & PASSED"][["EA_Interface_ID", "Interface_Name", "Tagged_DNG_Req_ID", "Traceability_Status"]].rename(
            columns={"EA_Interface_ID": "Artifact_ID", "Interface_Name": "Artifact_Name", "Tagged_DNG_Req_ID": "Linked_ID", "Traceability_Status": "Audit_Finding"}
        ),
        req_matrix[req_matrix["Requirement_Coverage_Status"] != "FULLY TRACED & VERIFIED"][["DNG_Req_ID", "Requirement_Summary", "Allocated_EA_Interfaces", "Requirement_Coverage_Status"]].rename(
            columns={"DNG_Req_ID": "Artifact_ID", "Requirement_Summary": "Artifact_Name", "Allocated_EA_Interfaces": "Linked_ID", "Requirement_Coverage_Status": "Audit_Finding"}
        ),
    ], ignore_index=True)

    excel_path = out_dir / "ASPICE_SYS4_Traceability_Report.xlsx"
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        feature_summary.to_excel(writer, sheet_name="1_Coverage_Summary", index=False)
        if_matrix.drop(columns=["Target_Interface_Name", "DNG_Req_ID"], errors="ignore").to_excel(
            writer, sheet_name="2_EA_Interface_Traceability", index=False
        )
        req_matrix.drop(columns=["Tagged_DNG_Req_ID", "Verified_Req_ID"], errors="ignore").to_excel(
            writer, sheet_name="3_DNG_Req_Traceability", index=False
        )
        gaps_df.to_excel(writer, sheet_name="4_Traceability_Gaps_Audit", index=False)

        green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
        yellow_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
        header_font = Font(bold=True)

        for sheet_name in writer.sheets:
            ws = writer.sheets[sheet_name]
            for cell in ws[1]:
                cell.font = header_font
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                for cell in row:
                    val = str(cell.value)
                    if "COVERED & PASSED" in val or "FULLY TRACED" in val:
                        cell.fill = green_fill
                    elif "GAP:" in val or "ERROR:" in val or "ALERT:" in val:
                        cell.fill = red_fill
                    elif "PENDING:" in val or "INCOMPLETE:" in val:
                        cell.fill = yellow_fill

    print(f"\n[OK] Generated Traceability Matrix & Coverage Report -> {excel_path}")
    print(f"[OK] Generated Feature Coverage Dashboard -> {out_dir / 'coverage_dashboard.png'}")

if __name__ == "__main__":
    run_audit()
