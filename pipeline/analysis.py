
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path
import json
from pipeline.etl import ZenEtlPipeline  
from pipeline.viz import ZentelVisuals
import logging

logger = logging.getLogger("__name__")

logging.basicConfig(level = logging.INFO, format= '%(levelname)s - %(message)s - %(asctime)s')

class Analysis:



    def compute_weekly_kpis(self, df: pd.DataFrame): #-> pd.DataFrame:
        """
        Compute weekly KPIs including SLA compliance, escalations, response/resolution times,
        and select top 2 and bottom 2 weeks per year based on avg resolution time.
        """ 
        logging.info('Generating weekly kpi report...')
        weekly_kpi = df.groupby(['year_resp','week_resp']).agg(
            total_tickets=('report_id','count'),
            resolved_tickets=('resolution_minutes', lambda x: x.notna().sum()),
            avg_response_time_sec=('response_seconds','mean'),
            avg_resolution_time_min=('resolution_minutes','mean'),
            
            # SLA COMPLIANCE RATES
            response_sla_pass_rate=('response_sla_pass', lambda x: (x == True).mean() * 100),
            resolution_sla_pass_rate=('resolution_sla_pass', lambda x: (x == True).mean() * 100),

            # ESCALATION RATE
            escalations=('escalated', lambda x: (x == True).sum()),
            escalation_rate=('escalated', lambda x: (x == True).mean() * 100),
        ).reset_index()

        weekly_kpi.to_csv('reports/files/weekly_kpi.csv')

      
        return weekly_kpi
    

    #  OPERATOR-LEVEL ANALYTICS
    

    def operator_ticket_distribution(self, df):
        logging.info('Analysing Operators perfromance...')
        """
        Pivot analysis:
        - How many tickets each operator closed
        - Average response & resolution time
        - Channel-wise distribution
        """

        #BASE METRICS
        operator_summary = df.groupby("operator").agg(
            total_tickets=("report_id", "count"),
            avg_response_sec=("response_seconds", "mean"),
            avg_resolution_min=("resolution_minutes", "mean")
        )

        #CHANNEL COUNTS PER OPERATOR
        channel_counts = pd.pivot_table(
            df,
            index="operator",
            columns="channel",
            values="report_id",
            aggfunc="count",
            fill_value=0
        )
        
        # Rename channel count columns for clarity
        channel_counts = channel_counts.add_prefix('count_')

        # CHANNEL-LEVEL TIME METRICS
        channel_time = pd.pivot_table(
            df,
            index="operator",
            columns="channel",
            values=["response_seconds", "resolution_minutes"],
            aggfunc="mean"
        )
        
        # Flatten the MultiIndex columns
        channel_time.columns = [f"{metric}_{channel}" for metric, channel in channel_time.columns]

        # Merge everything
        operator_full = operator_summary.join(channel_counts)
        operator_full = operator_full.join(channel_time)
        
        

        operator_full.to_csv("reports/files/operator_analytics.csv")

        return operator_full
    
    def manager_analytics(self, df):
        """
        Determine which managers have better-performing operators.
        Metrics calculated per manager:
        - Total tickets
        - Average response time
        - Average resolution time
        - SLA pass rates
        """
        mgr =  df.groupby("manager").agg(
            total_tickets=("report_id", "count"),
            avg_response_time=("response_seconds", "mean"),
            avg_resolution_time=("resolution_minutes", "mean"),
            response_sla_pass_rate=("response_sla_pass", lambda x: (x == True).mean() * 100),
            resolution_sla_pass_rate=("resolution_sla_pass", lambda x: (x == True).mean() * 100),
        ).sort_values("avg_response_time")

        mgr.to_csv("reports/files/manager_analytics.csv")

        return mgr
    
    def generate_escalations(self, df: pd.DataFrame):
        logging.info('Generating escalation report...')
        esc_df = df[df['escalated'] == True]
        
        esc_df.to_csv('reports/files/escalations.csv')

    
    def response_delay_factors(self, df: pd.DataFrame):
        """
        Analyze response delays
        """
        #df = self.df.copy()
        factors = {}
        categorical_cols = ['fault_type','report_channel','state_key','zone_desc','ticket_status','business_status']

        for col in categorical_cols:
            avg_resp = df.groupby(col)['response_seconds'].mean().sort_values(ascending=False)
            factors[col] = avg_resp
        
        # save to Excel
        with pd.ExcelWriter('reports/files/response_delay_factors.xlsx') as writer:
            for col, table in factors.items():
                table.to_frame(name='avg_response_seconds').to_excel(writer, sheet_name=col[:31])
        
        return factors

    def generate_recommendations(self, df: pd.DataFrame):
        """
        Generate summary recommendations
        """ 
        recs = []

        # High avg response time
        high_resp_issues = df[df['response_seconds'] > 10]
        if not high_resp_issues.empty:
            top_faults = high_resp_issues['fault_type'].value_counts().head(3).to_dict()
            recs.append(f"Top fault types causing delayed response: {top_faults}")
            top_channels = high_resp_issues['report_channel'].value_counts().head(3).to_dict()
            recs.append(f"Channels causing slow response: {top_channels}")
        
        # Escalations
        if df['escalated'][df['escalated'] == True].sum() > 0:
            recs.append(f"Total escalations: {df['escalated'][df['escalated'] == True].sum()} Consider reviewing resolution workflow and staffing.")
       
        return recs


    def run_pipeline(self): 

        logging.info('Starting Zentel pipeline...')

     
        zen = ZenEtlPipeline()
        #df = zen.load_tables(r"data/service_data.csv")
        tickets_df = zen.load_tables(r'data/service_data.csv')
        emp_df = zen.load_tables(r'data/employee.csv')
        chan_df = zen.load_tables(r'data/channel_type.csv')
        loc_df = zen.load_tables(r'data/location.csv')
        service_type_df = zen.load_tables(r'data/service_type.csv')

        zen_new = zen.clean_tickets(tickets_df)

        df_dict = {
            "employee": emp_df,
            "channel": chan_df,
            "location": loc_df,
            "service": service_type_df
        }



        #df_list = [tickets_df, chan_df, emp_df,loc_df, service_type_df]

        #zen_new_df = zen.enrich_tickets(df_list)
        zen_new_df = zen.enrich_tickets(tickets_df, df_dict)

        #print(zen_new_df['fault_type'].unique())
        #print(zen_new_df.head())
        #print(zen_new_df.columns)
        #print('Total size of data -',zen_new_df.shape[0])
        
        zen_new_df = zen.compute_sla_metrics(zen_new_df)

        zen_man_op = zen.manager_operator_performance(zen_new_df)

        #print(zen_man_op)
        
        zen_man_op.to_json('reports/files/manager_operator_report.json', orient='records', indent=4)

        #print(zen_man_op)

        self.generate_escalations(zen_new_df)
          
        self.response_delay_factors(zen_new_df)  

        self.operator_ticket_distribution(zen_new_df)
        self.manager_analytics(zen_new_df)

        recs = self.generate_recommendations(zen_new_df)

        zen_vz = ZentelVisuals(zen_new_df)
        zen_vz.run_other()

        logging.info('The end of Zentel pipeline...')
        #print(recs)

         


 

 



