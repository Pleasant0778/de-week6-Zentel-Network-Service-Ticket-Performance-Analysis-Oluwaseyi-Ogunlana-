import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path
import json
from pipeline.etl import ZenEtlPipeline  
import logging



logger = logging.getLogger("__name__")

logging.basicConfig(level = logging.INFO, format= '%(levelname)s - %(message)s - %(asctime)s')
  

class ZentelVisuals:

    def __init__(self, df: pd.DataFrame =None):
      self.df = df
    

    def ticket_trend_insights(self, date_col='ticket_open_time', freq='W'):
        """
        Enhanced trend analysis with insights and annotations
        Includes hourly trends for open and response times
        """
        #Weekly / Monthly Trend Data 
        trend_data = self.df.resample(freq, on=date_col).agg({
            'report_id': 'count',
            'resolution_sla_pass': 'mean',
            'resolution_minutes': 'median'
        })
        trend_data['sla_compliance_pct'] = trend_data['resolution_sla_pass'] * 100

        #Create the figure layout 
        fig = plt.figure(figsize=(16, 14))

        # MAIN plots
        ax1 = plt.subplot2grid((4, 2), (0, 0), colspan=2)
        ax2 = plt.subplot2grid((4, 2), (1, 0))

        ax3 = plt.subplot2grid((4, 2), (1, 1))
        ax4 = plt.subplot2grid((4, 2), (2, 0), colspan=2)
 
        #Ticket Volume Trend + Trend Line
        ax1.plot(trend_data.index, trend_data['report_id'],
                marker='o', linewidth=2, label='Ticket Volume', color='blue')

        ax1.set_title(' Ticket Volume Trend', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Number of Tickets')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
   
        
 
        #Count of tickets by open hour
        open_hourly = self.df.groupby('open_hour')['report_id'].count()

        # Count of tickets responded per hour
        resp_hourly = self.df.groupby('res_hour')['report_id'].count()

        #Hourly Ticket Opening
        open_hourly.plot(kind='bar', ax=ax2)
        ax2.set_title("Tickets Opened per Hour", fontweight="bold")
        ax2.set_xlabel("Hour of Day")
        ax2.set_ylabel("Tickets Opened")
        ax2.grid(True, alpha=0.3)

        #Hourly Ticket Response
        resp_hourly.plot(kind='bar', ax=ax3, color='orange')
        ax3.set_title("Issues Resolved per Hour", fontweight="bold")
        ax3.set_xlabel("Hour of Day")
        ax3.set_ylabel("Issues Responded")
        ax3.grid(True, alpha=0.3)

        #SLA by Hour  
         
        hourly_sla = self.df.groupby('open_hour')['resolution_sla_pass'].mean() * 100

        hourly_sla.plot(kind='line', marker='o', ax=ax4, linewidth=2)
        #ax4.axhline(y=90, color='red', linestyle='--', alpha=0.7, label='90% Target')
        ax4.set_title('SLA Compliance by Hour of Day', fontweight='bold')
        ax4.set_xlabel('Hour')
        ax4.set_ylabel('SLA Compliance (%)')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        ax4.set_xticks(range(0, 24, 2))

        
        #SAVE PLOT
         
        plt.tight_layout(rect=[0, 0.04, 1, 1])
        plt.savefig(f'reports/image/ticket_trend_insights_{date_col}.png', dpi=300)
        plt.close()
        
        logging.info('Generated "ticket_trend_insights" report')
        return trend_data

     
    
    def sla_root_cause_analysis(self):
        """
        Analyze what factors affect SLA compliance
        """
        temp_df = self.df.copy()
        
        # Analyze by different dimensions
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # By fault type
        fault_sla = temp_df.groupby('fault_type')['resolution_sla_pass'].mean().sort_values()
        fault_sla.plot(kind='barh', ax=axes[0,0], color='steelblue')
        axes[0,0].set_title('SLA Compliance by Fault Type')
        axes[0,0].set_xlabel('SLA Compliance Rate')
        
        #  By operator
        operator_sla = temp_df.groupby('operator')['resolution_sla_pass'].mean().sort_values()
        operator_sla.plot(kind='barh', ax=axes[0,1], color='lightcoral')
        axes[0,1].set_title('SLA Compliance by Operator')
        axes[0,1].set_xlabel('SLA Compliance Rate')
        
        #   By channel
        channel_sla = temp_df.groupby('channel')['resolution_sla_pass'].mean().sort_values()
        channel_sla.plot(kind='bar', ax=axes[1,0], color='lightgreen')
        axes[1,0].set_title('SLA Compliance by Channel')
        axes[1,0].set_xlabel('Channel')
        axes[1,0].set_ylabel('SLA Compliance Rate')
        
        #   By day of week
        temp_df['day_of_week'] = pd.to_datetime(temp_df['ticket_open_time']).dt.day_name()
        day_sla = temp_df.groupby('day_of_week')['resolution_sla_pass'].mean()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_sla = day_sla.reindex(day_order)
        day_sla.plot(kind='line', marker='o', ax=axes[1,1], color='purple')
        axes[1,1].set_title('SLA Compliance by Day of Week')
        axes[1,1].set_xlabel('Day of Week')
        axes[1,1].set_ylabel('SLA Compliance Rate')
        axes[1,1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('reports/image/sla_root_cause.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Return insights
        insights = {
            'worst_fault_type': fault_sla.idxmin(),
            'best_operator': operator_sla.idxmax(),
            'worst_channel': channel_sla.idxmin(),
            'best_day': day_sla.idxmax()
        }

        SLA_RESPONSE = 10

        # 1. SLA Breach Percentage
        sla_breach_pct = (self.df["response_seconds"] > SLA_RESPONSE).mean() * 100

        # 2. Average Response Time
        avg_response_time = self.df["response_seconds"].mean()

        # 3. Number of Tickets Delayed Beyond 1 Minute
        tickets_over_avg_res = (self.df["response_seconds"] > 15).sum()

        logging.info(f"SLA for response time breached (%): {sla_breach_pct}")
        #logging.info("Average Response Time: %s", avg_response_time)
        logging.info(f"Tickets > 15 secs: {tickets_over_avg_res}")
        
        return insights


    #Fault type vs Ticket Status
    
    def fault_status_heatmap(self):
        """
        Heatmap of fault types vs ticket status
        """
        table = pd.crosstab(self.df['fault_type'], self.df['ticket_status'])
        plt.figure(figsize=(10,6))
        sns.heatmap(table, annot=True, fmt='d', cmap='Blues')
        plt.title('Fault Type vs Ticket Status')
        plt.tight_layout()
        plt.savefig('reports/image/fault_status_heatmap.png')
        plt.close()
        return table

    #Response and Resolution Time Boxplots
 
    def response_resolution_boxplots(self):
        """
        Boxplots of response and resolution times per fault type
        """
        plt.figure(figsize=(12,6))
        sns.boxplot(x='fault_type', y='response_seconds', data=self.df)
        plt.xticks(rotation=45)
        plt.title('Response Time per Fault Type')
        plt.tight_layout()
        plt.savefig('reports/image/response_time_boxplot.png')
        plt.close()

        plt.figure(figsize=(12,6))
        sns.boxplot(x='fault_type', y='resolution_minutes', data=self.df)
        plt.xticks(rotation=45)
        plt.title('Resolution Time per Fault Type')
        plt.tight_layout()
        plt.savefig('reports/image/resolution_time_boxplot.png')
        plt.close()

    #SLA Compliance by Channel and State
    def sla_pivot_heatmap(self):
        """
        Pivot table heatmap: channel vs state_key for SLA compliance
        """
        pivot = pd.pivot_table(
            self.df,
            index='channel',
            columns='zone_desc',
            values='resolution_sla_pass',
            aggfunc='mean'
        )
        plt.figure(figsize=(12,6))
        sns.heatmap(pivot, annot=True, fmt=".2f", cmap='YlGnBu')
        plt.title('Resolution SLA Compliance: Channel vs State')
        plt.tight_layout()
        plt.savefig(f'reports/image/sla_channel_state_heatmap.png')
        plt.close()
        return pivot
    

        #SLA Compliance by Channel and State
    def fault_type_by_zone_pivot_heatmap(self):
        """
        Pivot table heatmap: channel vs state_key for SLA compliance
        """
        pivot = pd.pivot_table(
            self.df,
            index='fault_type',
            columns='zone_desc',
            values='report_id',
            aggfunc='count'
        )
        plt.figure(figsize=(12,6))
        sns.heatmap(pivot, annot=True, fmt=".2f", cmap='YlGnBu')
        plt.title('Resolution SLA Compliance: Channel vs State')
        plt.tight_layout()
        plt.savefig(f'reports/image/fault_type_by_zone_heatmap.png')
        plt.close()
        return pivot


    




    def resolution_by_weekday(self):
        """
        Analyze which days have the best resolution times
        """
        
        # Calculate metrics by day of week
        weekday_metrics = self.df.groupby('ticket_close_dow').agg({
            'report_id': 'count',
            'resolution_minutes': 'mean',
            'response_seconds': 'mean'
        }).round(2)
        
        # Reorder days logically
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekday_metrics = weekday_metrics.reindex(day_order)
        
        # Create subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Plot 1: Resolution time by day
        weekday_metrics['resolution_minutes'].plot(kind='bar', ax=ax1, color='lightcoral')
        ax1.set_title('Average Resolution Time by Day of Week')
        ax1.set_ylabel('Resolution Minutes')
        ax1.set_xlabel('Day of Week')
        ax1.tick_params(axis='x', rotation=45)
        
        # Plot 2: Ticket volume by day
        weekday_metrics['report_id'].plot(kind='bar', ax=ax2, color='skyblue')
        ax2.set_title('Ticket Volume by Day of Week')
        ax2.set_ylabel('Number of Tickets')
        ax2.set_xlabel('Day of Week')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('reports/image/resolution_by_weekday.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return weekday_metrics
    
    def fault_type_analysis(self):
        """
        Comprehensive fault type analysis with actionable insights
        """
        # Calculate key metrics by fault type
        fault_analysis = self.df.groupby('fault_type').agg({
            'report_id': 'count',
            'resolution_minutes': 'mean',
            'response_seconds': 'mean',
            'resolution_sla_pass': 'mean'
        }).round(2)
        
        fault_analysis.columns = ['ticket_count', 'avg_resolution_min', 'avg_response_sec', 'sla_success_rate']
        
        # Calculate impact score (volume × resolution time)
        fault_analysis['impact_score'] = (fault_analysis['ticket_count'] * fault_analysis['avg_resolution_min']) / 1000
        
        # Sort by impact score (most problematic first)
        fault_analysis = fault_analysis.sort_values('impact_score', ascending=False)
        
        # Create visualization
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Top 10 fault types by volume
        top_10_volume = fault_analysis.head(20).sort_values(by='ticket_count')
        ax1.barh(range(len(top_10_volume)), top_10_volume['ticket_count'], color='skyblue')
        ax1.set_yticks(range(len(top_10_volume)))
        ax1.set_yticklabels(top_10_volume.index)
        ax1.set_title('Distribution of Fault Types by Volume', fontweight='bold')
        ax1.set_xlabel('Number of Tickets')
        
        # Add count labels
        for i, v in enumerate(top_10_volume['ticket_count']):
            ax1.text(v, i, f' {v:,}', va='center', fontweight='bold')
        
        # 2. Worst SLA performance (bottom 10)
        worst_sla = fault_analysis.nsmallest(10, 'sla_success_rate').sort_values(by='sla_success_rate')
        colors = ['red' if x < 0.5 else 'orange' if x < 0.8 else 'yellow' for x in worst_sla['sla_success_rate']]
        bars = ax2.barh(range(len(worst_sla)), worst_sla['sla_success_rate'] * 100, color=colors)
        ax2.set_yticks(range(len(worst_sla)))
        ax2.set_yticklabels(worst_sla.index)
        ax2.set_title('Worst SLA Performance', fontweight='bold')
        ax2.set_xlabel('SLA Success Rate (%)')
        ax2.axvline(x=80, color='red', linestyle='--', alpha=0.7, label='80% Target')
        
        # 3. Longest resolution times
        slowest = fault_analysis.nlargest(10, 'avg_resolution_min').sort_values(by='avg_resolution_min')
        ax3.barh(range(len(slowest)), slowest['avg_resolution_min'], color='lightcoral')
        ax3.set_yticks(range(len(slowest)))
        ax3.set_yticklabels(slowest.index)
        ax3.set_title('Longest Resolution Times', fontweight='bold')
        ax3.set_xlabel('Average Resolution (Minutes)')
        
         # 3. Longest response times
        slowest = fault_analysis.nlargest(10, 'avg_response_sec').sort_values(by='avg_response_sec') 
        ax4.barh(range(len(slowest)), slowest['avg_response_sec'], color='lightcoral')
        ax4.set_yticks(range(len(slowest)))
        ax4.set_yticklabels(slowest.index)
        ax4.set_title('Longest Response Times', fontweight='bold')
        ax4.set_xlabel('Average Response (Secs)')
        
        plt.tight_layout()
        plt.savefig('reports/image/fault_type_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Print actionable insights
        logging.info("FAULT TYPE INSIGHTS:")
        logging.info(f"Total fault types: {len(fault_analysis)}")
        logging.info(f"Most common: {fault_analysis.index[0]} ({fault_analysis.iloc[0]['ticket_count']} tickets)")
        logging.info(f"Worst SLA: {worst_sla.index[0]} ({worst_sla.iloc[0]['sla_success_rate']:.1%})")
        logging.info(f"Slowest: {slowest.index[0]} ({slowest.iloc[0]['avg_resolution_min']:.0f} min)")
        
        return fault_analysis



    def channel_distribution(self):
      
        plt.figure(figsize=(10, 6))
        self.df['channel'].value_counts().sort_values().plot(kind='barh')
        plt.title('Channel Distribution')
        plt.xlabel('Count')
        plt.ylabel('Channel')
        plt.tight_layout()
         
        report_path = "reports/image/channel_distribution.png"   
        plt.savefig(report_path, dpi=300, bbox_inches='tight')
        plt.close()  
    
    def zone_distribution(self):
      
        plt.figure(figsize=(10, 6))
        self.df['zone_desc'].value_counts().sort_values().plot(kind='barh')
        plt.title('Zone Distribution')
        plt.xlabel('Count')
        plt.ylabel('zone_desc')
        plt.tight_layout()
         
        report_path = "reports/image/zone_desc_distribution.png"   
        plt.savefig(report_path, dpi=300, bbox_inches='tight')
        plt.close()  
    

    
    
    def run_other(self):
         
        self.ticket_trend_insights()
         

        self.sla_root_cause_analysis()
         
        self.fault_status_heatmap()
          
        self.response_resolution_boxplots()
         
        self.sla_pivot_heatmap()
  
        self.resolution_by_weekday()

        self.channel_distribution()
        self.fault_type_analysis() 
        self.fault_type_by_zone_pivot_heatmap()
        self.zone_distribution()