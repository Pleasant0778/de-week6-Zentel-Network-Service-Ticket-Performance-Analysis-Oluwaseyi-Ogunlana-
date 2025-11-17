import numpy as np
import pandas as pd
import glob
from typing import List, Dict
from pathlib import Path
import logging



logger = logging.getLogger("__name__")

logging.basicConfig(level = logging.INFO, format= '%(levelname)s - %(message)s - %(asctime)s')


class ZenEtlPipeline:

 

    def load_tables(self, file_path: str) -> pd.DataFrame:
         
        df = pd.read_csv(Path(file_path))

        logging.info("Loaded %s data from the folder", file_path)

        df_cols = df.columns

        refined_cols = [col.replace(' ','_').lower() for col in df_cols]

        logging.info('Normalized the column name in the dataframe')

        df.columns = refined_cols


        return df #pd.read_csv(Path(file_path))
    
    def clean_tickets(self, df: pd.DataFrame) -> pd.DataFrame:

        logging.info('Cleaning the dataframes')
        if 'report_id' in df.columns:
            try:
                df['service_code'] = df['report_id'].apply(lambda x:x.split('-')[3])
            except Exception as e:
                logging.info(f'The dataframe does not have Service Code')

        #print(df[['ticket_open_time', 'ticket_resp_time','issue_res_time','ticket_close_time']].head(5))
        date_cols_list = ['ticket_open_time', 'ticket_resp_time','issue_res_time','ticket_close_time']
       # print(df.columns.to_list())
        logging.info('changing date columns with object data type to datetime format')
        for col in date_cols_list:

            if col in df.columns.to_list():
                try:
                    df[col] = pd.to_datetime(df[col], format= "mixed",errors='coerce') #"%Y/%m/%d %H:%M:%S")
                    logging.debug(f'Converted {col} to date type', )

                except Exception as e:
                    logging.info(f'The dataframe {df} does not have {col}')
#'df[col].method(value, inplace=True)', try using 'df.method({col: value}, inplace=True)'

        # Fill all columns except 'ticket_close_time'

        logging.info('Replacing missing values with "Unknown"')
        for col in df.columns:
            if col not in date_cols_list:
                #df[col].fillna('Unknown', inplace=True) 
                df.fillna({col:'Unknown'}, inplace=True)

        cat_col_lis = ['report_channel','state_key','business_status','ticket_status', 'service_code']
        for col in cat_col_lis:
            if col in df.columns:
                try:
                    df[col] = df[col].astype('category')
                except Exception as e:
                        logging.info(f'The dataframe {df} does not have {col}')

        return df
    
    def enrich_tickets(self, base_df: pd.DataFrame, df_dict: dict) -> pd.DataFrame:

        logging.info('calling enriching method...')
        merged_df = base_df.copy()

        MERGE_RULES = {
        "employee": {"left_on": "operator", "right_on": "employee_name"},
        "channel":  {"left_on": "report_channel", "right_on": "channel_key"},
        "location": {"on": "state_key"},
        "service":  {"on": "service_code"}
        }


        for df_name, df in df_dict.items():
            if df is None:
                continue   

            rule = MERGE_RULES.get(df_name)
            if rule is None:
                continue    

            merged_df = pd.merge(
                merged_df,
                df,
                how="left",
                left_on=rule.get("left_on"),
                right_on=rule.get("right_on"),
                on=rule.get("on")
        )

        final_col_list = ['report_id', 'report_channel', 'customer_name', 'state_key','ticket_open_time', 'ticket_resp_time', 'issue_res_time', 'fault_type',
                          'operator', 'ticket_close_time', 'ticket_status', 'business_status','service_code', 'empoyee_id', 'manager_id', 'employee_name',
                          'designation', 'manager',  'channel', 'zone_desc','state',  'service_name']
        
        final_merged_df = merged_df[final_col_list] #.fillna('Unknown', inplace=True)

        final_merged_df['year_resp'] = final_merged_df['ticket_resp_time'].dt.isocalendar().year
        final_merged_df['week_resp'] = final_merged_df['ticket_resp_time'].dt.isocalendar().week
 
        final_merged_df['year_res'] = final_merged_df['issue_res_time'].dt.isocalendar().year
        final_merged_df['week_res'] = final_merged_df['issue_res_time'].dt.isocalendar().week

        #check for duplicates
        logging.info('Checking for duplicates...')
        if final_merged_df.duplicated().sum() > 0:
            
            logging.info(f'There are {final_merged_df.duplicated().sum()} duplicates in the {final_merged_df.shape[0]} records of the data')
            final_merged_df.drop_duplicates(inplace=True)
            logging.info('All duplicates removes successfully!!!')

            #print(final_merged_df.info())

        print('Total size of data after enrichment-',final_merged_df.shape[0]) 

        return final_merged_df
    
    
    
    def compute_sla_metrics(self, df: pd.DataFrame) -> pd.DataFrame:

        def get_resl_cat(col):
            if col < 30:
                 return 'Excellent' 
            elif col >= 30 and col < 60:
                return 'Good'
            elif col >= 60 and col < 180:
                return 'Fair'
            else:
                return 'Critical'
        df['response_seconds'] = (df['ticket_resp_time'] - df['ticket_open_time']).dt.total_seconds()
        df['response_sla_pass'] =  df['response_seconds'].apply(lambda x: True if x <= 10 else False)
        df['resolution_minutes'] = ((df['issue_res_time'] - df['ticket_resp_time']).dt.total_seconds())/60
        df['resolution_sla_pass'] =  df['resolution_minutes'].apply(lambda x: True if x <= 180 else False)
        df['resolution_category'] = df['resolution_minutes'].apply(get_resl_cat)
        df['escalated'] = df['resolution_minutes'].apply(lambda x: True if x > 180 else False)
        df['ticket_handle_time_mins'] = ((df['ticket_close_time'] - df['ticket_open_time']).dt.total_seconds()) / 60
        df['ticket_close_dow'] = pd.to_datetime(df['ticket_close_time']).dt.day_name()
        df['open_hour'] = pd.to_datetime(df['ticket_open_time']).dt.hour
        df['res_hour'] = pd.to_datetime(df['issue_res_time']).dt.hour
    
        
        avg_response_time = df['response_seconds'].mean()
        # df['avg_response_status'] = df['response_seconds'].apply(lambda x:'PASS' if x <= avg_response_time <= 15 else 'FAIL'

        avg_response_status = 'PASS' if avg_response_time <= 15 else 'FAIL'
 
        logging.info(f"\nAverage Response Time: {avg_response_time:.2f} seconds ({avg_response_status})")

        return df
    
    
    def manager_operator_performance(self, df: pd.DataFrame) -> pd.DataFrame:
        logging.info('checking manager/operator perfromance')
        grouped = df.groupby(['manager', 'operator']).agg(
            total_tickets=('report_id', 'count'),
            avg_response_time_sec=('response_seconds', 'mean'),
            avg_resolution_time_min=('resolution_minutes', 'mean'),
            response_sla_pass_rate=('response_sla_pass', lambda x: (x == True).mean() * 100),
            resolution_sla_pass_rate=('resolution_sla_pass', lambda x: (x == True).mean() * 100),
            escalations=('escalated', lambda x: (x == True).sum())
        ).reset_index()

         
        ranked = grouped.sort_values(
            by=['total_tickets', 'avg_resolution_time_min','avg_response_time_sec'], 
            ascending=[False, True, True]
        ).reset_index(drop=True)

        ranked['Rank'] = ranked.index + 1

        return ranked


        

 