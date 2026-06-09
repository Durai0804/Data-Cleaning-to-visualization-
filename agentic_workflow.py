"""
Agentic AI Workflow for Data Cleaning to Data Visualization
Complete end-to-end pipeline using AI agents
"""

import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
from data_cleaning_agent import DataCleaningAgent
from data_visualization_agent import DataVisualizationAgent
import os
from datetime import datetime
import json


def convert_to_native_types(obj):
    if isinstance(obj, dict):
        return {key: convert_to_native_types(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convert_to_native_types(item) for item in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.generic,)):
        return obj.item()
    else:
        try:
            if isinstance(obj, float) and (obj != obj):
                return None
            return obj
        except Exception:
            try:
                return str(obj)
            except Exception:
                return None


class AgenticWorkflow:
    """
    Main workflow orchestrator that coordinates data cleaning and visualization agents
    """
    
    def __init__(self, use_ai: bool = True):
        """
        Initialize the agentic workflow
        
        Args:
            use_ai: Whether to use AI for decision-making (uses free APIs)
        """
        self.cleaning_agent = DataCleaningAgent(use_ai=use_ai)
        self.viz_agent = DataVisualizationAgent()
        self.use_ai = use_ai
        self.workflow_log = []
        
        # Create output directories
        os.makedirs("output", exist_ok=True)
        os.makedirs("visualizations", exist_ok=True)
        os.makedirs("cleaned_data", exist_ok=True)
    
    def load_data(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        Load data from various file formats
        
        Supported formats: CSV, Excel, JSON, Parquet
        """
        print(f"\n{'='*60}")
        print(f"Loading data from: {file_path}")
        print(f"{'='*60}")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_ext == '.csv':
                df = pd.read_csv(file_path, **kwargs)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path, **kwargs)
            elif file_ext == '.json':
                df = pd.read_json(file_path, **kwargs)
            elif file_ext == '.parquet':
                df = pd.read_parquet(file_path, **kwargs)
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
            
            print(f"✓ Successfully loaded {len(df)} rows and {len(df.columns)} columns")
            self.workflow_log.append({
                'step': 'load_data',
                'timestamp': datetime.now().isoformat(),
                'rows': int(len(df)),
                'columns': int(len(df.columns))
            })
            
            return df
            
        except Exception as e:
            print(f"✗ Error loading data: {str(e)}")
            raise
    
    def run_workflow(self, input_file: str, output_name: str = None, 
                    auto_clean: bool = True, auto_visualize: bool = True) -> dict:
        """
        Run the complete agentic workflow from data loading to visualization
        
        Args:
            input_file: Path to input data file
            output_name: Base name for output files (defaults to input filename)
            auto_clean: Automatically clean the data
            auto_visualize: Automatically create visualizations
            
        Returns:
            Dictionary with workflow results and metadata
        """
        print("\n" + "="*60)
        print("AGENTIC AI DATA WORKFLOW")
        print("="*60)
        print(f"Mode: {'AI-Powered' if self.use_ai else 'Rule-Based'}")
        print(f"Auto Clean: {auto_clean}")
        print(f"Auto Visualize: {auto_visualize}")
        print("="*60 + "\n")
        
        if output_name is None:
            output_name = os.path.splitext(os.path.basename(input_file))[0]
        
        results = {
            'input_file': input_file,
            'output_name': output_name,
            'start_time': datetime.now().isoformat(),
            'workflow_steps': []
        }
        
        try:
            # Step 1: Load Data
            print("\n[STEP 1/4] Loading Data...")
            df_raw = self.load_data(input_file)
            results['workflow_steps'].append({
                'step': 'load',
                'status': 'success',
                'rows': int(len(df_raw)),
                'columns': int(len(df_raw.columns))
            })
            
            # Step 2: Analyze Data Quality
            print("\n[STEP 2/4] Analyzing Data Quality...")
            quality_analysis = self.cleaning_agent.analyze_data_quality(df_raw)
            
            print(f"\nData Quality Report:")
            print(f"  Total Rows: {quality_analysis['total_rows']}")
            print(f"  Total Columns: {quality_analysis['total_columns']}")
            print(f"  Duplicate Rows: {quality_analysis['duplicate_rows']}")
            
            missing_cols = [k for k, v in quality_analysis['missing_values'].items() if v > 0]
            if missing_cols:
                print(f"  Columns with Missing Values: {len(missing_cols)}")
                for col in missing_cols[:5]:  # Show first 5
                    pct = quality_analysis['missing_values'][col] / len(df_raw) * 100
                    print(f"    - {col}: {quality_analysis['missing_values'][col]} ({pct:.1f}%)")
            
            if quality_analysis['outliers_detected']:
                print(f"  Columns with Outliers: {len(quality_analysis['outliers_detected'])}")
            
            results['workflow_steps'].append({
                'step': 'analyze',
                'status': 'success',
                'quality_metrics': {
                    'duplicates': int(quality_analysis['duplicate_rows']),
                    'missing_values': int(sum(quality_analysis['missing_values'].values())),
                    'outliers': int(sum(quality_analysis['outliers_detected'].values()))
                }
            })
            
            # Step 3: Clean Data
            if auto_clean:
                print("\n[STEP 3/4] Cleaning Data (AI-Powered)...")
                df_cleaned = self.cleaning_agent.clean_data(df_raw, auto_mode=True)
                
                # Save cleaned data
                cleaned_file = f"cleaned_data/{output_name}_cleaned.csv"
                df_cleaned.to_csv(cleaned_file, index=False)
                print(f"\n✓ Cleaned data saved to: {cleaned_file}")
                
                # Print cleaning report
                print("\nCleaning Actions Taken:")
                for log_entry in self.cleaning_agent.cleaning_log:
                    print(f"  - {log_entry}")
                
                results['workflow_steps'].append({
                    'step': 'clean',
                    'status': 'success',
                    'rows_before': int(len(df_raw)),
                    'rows_after': int(len(df_cleaned)),
                    'cleaned_file': cleaned_file,
                    'cleaning_log': self.cleaning_agent.cleaning_log
                })
            else:
                df_cleaned = df_raw
                results['workflow_steps'].append({
                    'step': 'clean',
                    'status': 'skipped'
                })
            
            # Step 4: Visualize Data
            if auto_visualize:
                print("\n[STEP 4/4] Creating Visualizations (AI-Powered)...")
                viz_files = self.viz_agent.auto_visualize(df_cleaned)
                
                results['workflow_steps'].append({
                    'step': 'visualize',
                    'status': 'success',
                    'visualizations_created': len(viz_files),
                    'viz_files': viz_files
                })
            else:
                results['workflow_steps'].append({
                    'step': 'visualize',
                    'status': 'skipped'
                })
            
            # Save workflow report
            results['end_time'] = datetime.now().isoformat()
            results['status'] = 'success'
            
            # Convert numpy/pandas types to native Python types for JSON serialization
            results_serializable = convert_to_native_types(results)
            
            report_file = f"output/{output_name}_workflow_report.json"
            with open(report_file, 'w') as f:
                json.dump(results_serializable, f, indent=2)
            
            print("\n" + "="*60)
            print("WORKFLOW COMPLETE!")
            print("="*60)
            print(f"\nSummary:")
            print(f"  ✓ Data loaded: {len(df_raw)} rows")
            if auto_clean:
                print(f"  ✓ Data cleaned: {len(df_cleaned)} rows")
            if auto_visualize:
                print(f"  ✓ Visualizations created: {len(self.viz_agent.visualizations_created)}")
            print(f"  ✓ Workflow report: {report_file}")
            print("="*60 + "\n")
            
            return results
            
        except Exception as e:
            results['status'] = 'error'
            results['error'] = str(e)
            results['end_time'] = datetime.now().isoformat()
            
            print(f"\n✗ Workflow Error: {str(e)}")
            raise
    
    def get_summary(self) -> str:
        """Get a text summary of the workflow execution"""
        return "\n".join(self.workflow_log)


def main():
    """Example usage of the agentic workflow"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║     AGENTIC AI DATA CLEANING & VISUALIZATION WORKFLOW       ║
    ║                   100% FREE & OPEN SOURCE                    ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize workflow
    workflow = AgenticWorkflow(use_ai=True)
    
    # Check if example data exists, otherwise prompt user
    example_file = "example_data.csv"
    
    if os.path.exists(example_file):
        print(f"Found example data file: {example_file}")
        print("Running workflow on example data...\n")
        
        # Run the complete workflow
        results = workflow.run_workflow(
            input_file=example_file,
            output_name="example_output",
            auto_clean=True,
            auto_visualize=True
        )
        
        print("\n✓ Workflow completed successfully!")
        print(f"\nCheck the following directories:")
        print(f"  - cleaned_data/ : Contains cleaned CSV files")
        print(f"  - visualizations/ : Contains all generated charts")
        print(f"  - output/ : Contains workflow reports")
        
    else:
        print(f"Example data file '{example_file}' not found.")
        print("\nTo use this workflow:")
        print("1. Place your data file (CSV, Excel, JSON, or Parquet) in this directory")
        print("2. Run: python agentic_workflow.py")
        print("3. Or use in your code:")
        print("""
        from agentic_workflow import AgenticWorkflow
        
        workflow = AgenticWorkflow(use_ai=True)
        results = workflow.run_workflow(
            input_file='your_data.csv',
            auto_clean=True,
            auto_visualize=True
        )
        """)


if __name__ == "__main__":
    main()
