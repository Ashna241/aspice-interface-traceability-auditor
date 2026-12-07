import pandas as pd
from pathlib import Path

def generate_mock_exports():
    data_dir = Path("data")
    data_dir.mkdir(parents=True, exist_ok=True)

    # 1. DNG System Requirements Export (SYS.2)
    dng_reqs = pd.DataFrame([
        {"DNG_Req_ID": "SYS_REQ_101", "Feature_Module": "FID", "ASIL_Rating": "QM", "Requirement_Summary": "Camera Frame Ingestion to FID Inference Engine"},
        {"DNG_Req_ID": "SYS_REQ_102", "Feature_Module": "FID", "ASIL_Rating": "QM", "Requirement_Summary": "FID Authentication Result Broadcast over SOME/IP"},
        {"DNG_Req_ID": "SYS_REQ_103", "Feature_Module": "OCPC", "ASIL_Rating": "ASIL-B", "Requirement_Summary": "3D ToF & IR Sensor Fusion Input to OCPC Classifier"},
        {"DNG_Req_ID": "SYS_REQ_104", "Feature_Module": "OCPC", "ASIL_Rating": "ASIL-B", "Requirement_Summary": "Child Seat Detection Status Transmission to Airbag ECU"},
        {"DNG_Req_ID": "SYS_REQ_105", "Feature_Module": "OOP", "ASIL_Rating": "ASIL-B", "Requirement_Summary": "Driver Head-to-Steering Distance Vector Interface"},
        {"DNG_Req_ID": "SYS_REQ_106", "Feature_Module": "OOP", "ASIL_Rating": "ASIL-B", "Requirement_Summary": "OOP Airbag Suppression Trigger Signal over CAN-FD"},
        {"DNG_Req_ID": "SYS_REQ_107", "Feature_Module": "SBD", "ASIL_Rating": "ASIL-A", "Requirement_Summary": "Optical Buckle & Webbing State to Cluster HMI"},
        {"DNG_Req_ID": "SYS_REQ_108", "Feature_Module": "Heart_Rate", "ASIL_Rating": "QM", "Requirement_Summary": "rPPG Facial ROI Signal Stream to Wellness Manager"},
        {"DNG_Req_ID": "SYS_REQ_109", "Feature_Module": "Breathing_Rate", "ASIL_Rating": "QM", "Requirement_Summary": "Chest Micro-Motion Radar/IR Interface to Drowsiness Arbiter"},
        {"DNG_Req_ID": "SYS_REQ_110", "Feature_Module": "OCPC", "ASIL_Rating": "ASIL-B", "Requirement_Summary": "OCPC Watchdog Heartbeat & Fault Reporting Interface"},
    ])

    # 2. Sparx Enterprise Architect (EA) Architectural Interfaces Export (SYS.3)
    ea_interfaces = pd.DataFrame([
        {"EA_Interface_ID": "EA_IF_001", "Interface_Name": "IF_Cam_RawFrame_MIPI", "Source_Block": "IR_Camera_Driver", "Target_Block": "FID_Engine", "Protocol": "MIPI-CSI2", "Tagged_DNG_Req_ID": "SYS_REQ_101"},
        {"EA_Interface_ID": "EA_IF_002", "Interface_Name": "IF_FID_AuthStatus", "Source_Block": "FID_Engine", "Target_Block": "Vehicle_Gateway", "Protocol": "SOME/IP", "Tagged_DNG_Req_ID": "SYS_REQ_102"},
        {"EA_Interface_ID": "EA_IF_003", "Interface_Name": "IF_SensorFusion_PointCloud", "Source_Block": "Perception_Preproc", "Target_Block": "OCPC_Classifier", "Protocol": "Shared_Memory", "Tagged_DNG_Req_ID": "SYS_REQ_103"},
        {"EA_Interface_ID": "EA_IF_004", "Interface_Name": "IF_OCPC_AirbagSuppress", "Source_Block": "OCPC_Classifier", "Target_Block": "Restraint_Control_ECU", "Protocol": "CAN-FD", "Tagged_DNG_Req_ID": "SYS_REQ_104"},
        {"EA_Interface_ID": "EA_IF_005", "Interface_Name": "IF_OOP_HeadPoseVector", "Source_Block": "Head_Tracker", "Target_Block": "OOP_Evaluator", "Protocol": "Internal_IPC", "Tagged_DNG_Req_ID": "SYS_REQ_105"},
        {"EA_Interface_ID": "EA_IF_006", "Interface_Name": "IF_OOP_DeployInhibit", "Source_Block": "OOP_Evaluator", "Target_Block": "Restraint_Control_ECU", "Protocol": "CAN-FD", "Tagged_DNG_Req_ID": "SYS_REQ_106"},
        {"EA_Interface_ID": "EA_IF_007", "Interface_Name": "IF_SBD_BeltState_HMI", "Source_Block": "SBD_Detector", "Target_Block": "Instrument_Cluster", "Protocol": "CAN-FD", "Tagged_DNG_Req_ID": "SYS_REQ_107"},
        {"EA_Interface_ID": "EA_IF_008", "Interface_Name": "IF_rPPG_VitalStream", "Source_Block": "VitalSigns_Algo", "Target_Block": "Cabin_Wellness_Mgr", "Protocol": "SOME/IP", "Tagged_DNG_Req_ID": "SYS_REQ_108"},
        {"EA_Interface_ID": "EA_IF_009", "Interface_Name": "IF_RespRate_Drowsiness", "Source_Block": "VitalSigns_Algo", "Target_Block": "Drowsiness_Arbiter", "Protocol": "Internal_IPC", "Tagged_DNG_Req_ID": "SYS_REQ_109"},
        {"EA_Interface_ID": "EA_IF_010", "Interface_Name": "IF_Diag_UDS_DebugPort", "Source_Block": "DMS_Core_App", "Target_Block": "Diagnostic_Manager", "Protocol": "DoIP", "Tagged_DNG_Req_ID": ""},
        {"EA_Interface_ID": "EA_IF_011", "Interface_Name": "IF_Legacy_NVM_Sync", "Source_Block": "FID_Engine", "Target_Block": "NVM_Storage", "Protocol": "SPI", "Tagged_DNG_Req_ID": "SYS_REQ_999"},
    ])

    # 3. DNG System Integration Test Cases Export (SYS.4)
    dng_tests = pd.DataFrame([
        {"Test_Case_ID": "TC_SYS4_001", "Test_Name": "Verify MIPI Frame Rate & Timestamp Sync", "Verified_Req_ID": "SYS_REQ_101", "Target_Interface_Name": "IF_Cam_RawFrame_MIPI", "Execution_Status": "Passed"},
        {"Test_Case_ID": "TC_SYS4_002", "Test_Name": "Verify FID SOME/IP Serialization & Timeout", "Verified_Req_ID": "SYS_REQ_102", "Target_Interface_Name": "IF_FID_AuthStatus", "Execution_Status": "Passed"},
        {"Test_Case_ID": "TC_SYS4_003", "Test_Name": "Verify OCPC Shared Memory Zero-Copy Latency", "Verified_Req_ID": "SYS_REQ_103", "Target_Interface_Name": "IF_SensorFusion_PointCloud", "Execution_Status": "Passed"},
        {"Test_Case_ID": "TC_SYS4_004", "Test_Name": "Verify OCPC Child Seat CAN-FD E2E CRC", "Verified_Req_ID": "SYS_REQ_104", "Target_Interface_Name": "IF_OCPC_AirbagSuppress", "Execution_Status": "Failed"},
        {"Test_Case_ID": "TC_SYS4_005", "Test_Name": "Verify OCPC Child Seat Signal Debounce", "Verified_Req_ID": "SYS_REQ_104", "Target_Interface_Name": "IF_OCPC_AirbagSuppress", "Execution_Status": "Passed"},
        {"Test_Case_ID": "TC_SYS4_006", "Test_Name": "Verify OOP Head Vector IPC Boundary Values", "Verified_Req_ID": "SYS_REQ_105", "Target_Interface_Name": "IF_OOP_HeadPoseVector", "Execution_Status": "Passed"},
        {"Test_Case_ID": "TC_SYS4_007", "Test_Name": "Verify OOP Airbag Inhibit Signal Latency < 20ms", "Verified_Req_ID": "SYS_REQ_106", "Target_Interface_Name": "IF_OOP_DeployInhibit", "Execution_Status": "Not_Run"},
        {"Test_Case_ID": "TC_SYS4_008", "Test_Name": "Verify SBD Buckle State CAN-FD Frame Mapping", "Verified_Req_ID": "SYS_REQ_107", "Target_Interface_Name": "IF_SBD_BeltState_HMI", "Execution_Status": "Passed"},
    ])

    dng_reqs.to_csv(data_dir / "dng_sys_requirements.csv", index=False)
    ea_interfaces.to_csv(data_dir / "ea_interfaces_export.csv", index=False)
    dng_tests.to_csv(data_dir / "dng_sys_integration_tests.csv", index=False)

    print("[OK] Exported simulated DNG Requirements (10), EA Interfaces (11), and DNG SYS.4 Tests (8) into data/")

if __name__ == "__main__":
    generate_mock_exports()
