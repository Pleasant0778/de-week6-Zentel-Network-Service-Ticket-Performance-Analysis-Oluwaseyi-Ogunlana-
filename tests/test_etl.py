import pytest
import pandas as pd
from pipeline.etl import ZenEtlPipeline

def test_clean_tickets():
    test_df = df = pd.DataFrame({
    'ticket_open_time': ['2024-01-15 08:30:00', '2024-01-15 14:45:00','2024-01-16 09:15:00','2024-01-16 16:20:00','2024-01-17 10:05:00'],
    'ticket_close_time': ['2024-01-15 10:15:00',  '2024-01-15 16:30:00','2024-01-16 11:45:00', '2024-01-17 09:10:00', '2024-01-17 14:20:00'],
    'issue_res_time': ['2024-01-15 08:45:00', '2024-01-15 15:00:00','2024-01-16 09:30:00','2024-01-16 16:35:00', '2024-01-17 10:20:00'],
    'fault_type': [ None,'Routine Service','Customers End', None,'Line damage']
    })
    zen_test = ZenEtlPipeline()

    clean_test_df = zen_test.clean_tickets(test_df)

    #assert clean_test_df['ticket_open_time'] == 'datetime64[ns]'
    assert pd.api.types.is_datetime64_ns_dtype(clean_test_df['ticket_open_time'])
    assert pd.api.types.is_datetime64_ns_dtype(clean_test_df['ticket_close_time'])
    assert pd.api.types.is_datetime64_ns_dtype(clean_test_df['issue_res_time'])

    assert clean_test_df['fault_type'].iloc[0] == 'Unknown'

   

def test_enrich_tickets():
    tickets_df = pd.DataFrame({
        "report_id": ["AXA-20201231-1101-WLESS", "AXA-20201231-1102-WLESS", "AXA-20201231-1103-WLESS"],
        "report_channel": ["CH01","CH02", "CH99"],    
        "customer_name": ["Access", "Arik","Bates"],
        "state_key": ["NGS001", "NGS002","NGS003"],
        "ticket_open_time": ["2020/12/31 17:07:04", "2020/12/31 17:12:00", "2020/12/31 18:12:00"],
        "ticket_resp_time": ["12/31/2020 17:10", "12/31/2020 17:20","12/31/2020 19:20"],
        "issue_res_time": ["12/31/2020 20:44", "12/31/2020 21:00", "12/31/2020 22:00"],
        "fault_type": [None, "Network", 'Routine Service'],
        "operator": ["Tunde", "Bola", "Vitus"],
        "ticket_close_time": ["2020/12/31 18:59:53", "2020/12/31 19:59:53", "2020/12/31 30:59:53"],
        "ticket_ctatus": ["Active", "Completed", "Completed"],
        "business_status": ["Open", "Closed", "Closed"]
    })
 
    channel_df = pd.DataFrame({
        "channel_key": ["CH01", "CH02"],
        "channel": ["Social Media", "Chatbot"]
    })

    zen_test = ZenEtlPipeline()

    clean_tic_test_df = zen_test.clean_tickets(tickets_df)
    clean_cha_test_df = zen_test.clean_tickets(channel_df)

    expected_test_df = pd.merge(
        clean_tic_test_df,
        clean_cha_test_df,
        how='left',
        left_on='report_channel',
        right_on='channel_key'
    )


    #print('\n', expected_test_df)
    #print('\n', pd.isna(expected_test_df['channel'][expected_test_df['report_id'] == 'AXA-20201231-1103-WLESS']))
    #print('\n', expected_test_df['report_channel'][expected_test_df['report_id'] == 'AXA-20201231-1103-WLESS'].values[0])
    #print(expected_test_df['report_channel'][expected_test_df['report_id'] == 'AXA-20201231-1103-WLESS'])

    assert expected_test_df['report_channel'][expected_test_df['report_id'] == 'AXA-20201231-1103-WLESS'].values[0] == 'CH99'
    #assert expected_test_df['channel'][expected_test_df['report_id'] == 'AXA-20201231-1103-WLESS'].values[0] == np.nan
    assert pd.isna(expected_test_df['channel'][expected_test_df['report_id'] == 'AXA-20201231-1103-WLESS'].values[0])
     