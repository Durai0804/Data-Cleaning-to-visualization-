"""
Quick Start Script - Simplest way to use the Agentic AI Workflow
"""

from agentic_workflow import AgenticWorkflow
import os
import sys

def main():
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║     AGENTIC AI DATA CLEANING & VISUALIZATION WORKFLOW       ║
    ║                   100% FREE & OPEN SOURCE                    ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Check if file path provided as argument
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        # Try to find example data or prompt user
        if os.path.exists("example_data.csv"):
            input_file = "example_data.csv"
            print(f"Using example data: {input_file}\n")
        else:
            print("Please provide a data file path:")
            print("  python quick_start.py your_data.csv")
            print("\nOr place 'example_data.csv' in this directory.")
            return
    
    if not os.path.exists(input_file):
        print(f"Error: File '{input_file}' not found!")
        return
    
    # Initialize and run workflow
    print(f"Processing: {input_file}")
    print("-" * 60)
    
    workflow = AgenticWorkflow(use_ai=True)
    
    try:
        results = workflow.run_workflow(
            input_file=input_file,
            auto_clean=True,
            auto_visualize=True
        )
        
        print("\n" + "="*60)
        print("SUCCESS! Your workflow is complete.")
        print("="*60)
        print("\nOutput files:")
        print(f"  📁 Cleaned data: cleaned_data/")
        print(f"  📊 Visualizations: visualizations/")
        print(f"  📄 Report: output/")
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nMake sure:")
        print("  1. Your data file is in a supported format (CSV, Excel, JSON, Parquet)")
        print("  2. All dependencies are installed: pip install -r requirements.txt")
        print("  3. The file path is correct")

if __name__ == "__main__":
    main()
