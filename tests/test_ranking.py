import pytest
import pandas as pd
from pipeline.etl import ZenEtlPipeline

def test_manager_operator_performance():
     
    zen_test = ZenEtlPipeline()
 
    """df_enriched = pd.DataFrame({
        "report_id": ["AXA-20201231-1101-WLESS", "AXA-20201231-1102-WLESS", 
                      "AXA-20201231-1103-WLESS",  "AXA-20201231-1104-WLESS", 
                      "AXA-20201231-1105-WLESS" ],
        "manager": ["Victor", "Victor", "Kerry", "Kerry","Victor"],
        "operator": ["Bola", "John", "Jennifer", "Myers","Bola"],
        "resolution_minutes": [120, 240, 60, 180, 190],  
        "response_seconds": [5, 15, 8, 12, 16],
        "resolution_sla_pass": [True, False, True, True, False],
        "response_sla_pass": [True, False, True, True, False],
         "escalated":[False, False, False, False,True]
    })
    """

    df_enriched = pd.DataFrame({
        "report_id": [
            "AXA-20201231-1101-WLESS", "AXA-20201231-1102-WLESS", 
            "AXA-20201231-1103-WLESS", "AXA-20201231-1104-WLESS", 
            "AXA-20201231-1105-WLESS", "AXA-20201231-1106-WLESS"
        ],
        "manager": ["Victor", "Victor", "Kerry", "Kerry", "Victor", "Kerry"],
        "operator": ["Bola", "John", "Jennifer", "Myers", "Bola", "Jennifer"],
        "resolution_minutes": [120, 240, 60, 180, 190, 50],
        "response_seconds": [5, 15, 8, 12, 16, 6],
        "resolution_sla_pass": [True, False, True, True, False, True],
        "response_sla_pass": [True, False, True, True, False, True],
        "escalated": [False, False, False, False, True, False]
    })
    

 
    ranking_test_df = zen_test.manager_operator_performance(df_enriched)
    #print("\n",ranking_test_df)

    assert ranking_test_df.iloc[0]['manager'] == "Kerry"
    assert ranking_test_df.iloc[0]['operator'] == "Jennifer"

