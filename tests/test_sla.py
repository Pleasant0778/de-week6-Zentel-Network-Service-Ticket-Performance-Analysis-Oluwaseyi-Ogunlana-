import pytest
import pandas as pd
from pipeline.etl import ZenEtlPipeline

def test_sla_calculations():
    
    zen_test = ZenEtlPipeline()
     
    df = pd.DataFrame({
        "report_id": ["AXA-20201231-1101-WLESS"],
        "ticket_open_time": [pd.Timestamp("2025-01-01 08:00:00")],
        "ticket_resp_time": [pd.Timestamp("2025-01-01 08:00:05")],  
        "issue_res_time": [pd.Timestamp("2025-01-01 09:00:05")] ,
        "ticket_close_time": [pd.Timestamp("2025-01-01 09:05:00")]  
    })

    
    df_sla = zen_test.compute_sla_metrics(df)

     
    assert df_sla.loc[0, "response_sla_pass"] == True, "Response SLA failed unexpectedly"

     
    assert df_sla.loc[0, "resolution_sla_pass"] == True, "Resolution SLA failed unexpectedly"

    
    assert df_sla.loc[0, "resolution_category"] == "Fair", "Resolution category incorrect"

    # 4. Escalation test: resolution > 180 mins
    df_escalation = pd.DataFrame({
        "report_id": ["TAXA-20201231-1102-WLESS"],
        "ticket_open_time": [pd.Timestamp("2025-01-01 08:00:00")],
        "ticket_resp_time": [pd.Timestamp("2025-01-01 08:05:00")],
        "issue_res_time": [pd.Timestamp("2025-01-01 11:06:00")] ,
         "ticket_close_time": [pd.Timestamp("2025-01-01 11:10:00")]  
    })
    df_escalation_sla = zen_test.compute_sla_metrics(df_escalation)
    
    assert df_escalation_sla.loc[0, "escalated"] == True, "Escalation logic failed"
