# 🤖 Agentic AI Data Cleaning & Visualization Workflow

A complete, **100% FREE** agentic AI workflow that automatically cleans your data and creates intelligent visualizations. No API keys required, no paid services needed!

## ✨ Features

- **🤖 AI-Powered Data Cleaning**: Automatically detects and fixes data quality issues
  - Removes duplicates
  - Handles missing values intelligently
  - Detects and handles outliers
  - Standardizes column names
  - Removes whitespace issues

- **📊 Intelligent Data Visualization**: Automatically creates appropriate visualizations
  - Correlation heatmaps
  - Distribution plots
  - Box plots
  - Count plots for categorical data
  - Categorical vs numeric comparisons
  - Summary statistics tables

- **🔄 End-to-End Workflow**: One command to go from raw data to cleaned data + visualizations

- **💰 100% Free**: Uses only free, open-source libraries and free AI APIs

## 🚀 Quick Start

### Installation

1. **Clone or download this repository**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

### Usage

#### Option 1: Command Line (with example data)

```bash
python agentic_workflow.py
```

#### Option 2: Python Script

```python
from agentic_workflow import AgenticWorkflow

# Initialize the workflow
workflow = AgenticWorkflow(use_ai=True)

# Run complete workflow
results = workflow.run_workflow(
    input_file='your_data.csv',
    output_name='my_analysis',
    auto_clean=True,
    auto_visualize=True
)
```

#### Option 3: Step-by-Step Usage

```python
from agentic_workflow import AgenticWorkflow
from data_cleaning_agent import DataCleaningAgent
from data_visualization_agent import DataVisualizationAgent
import pandas as pd

# Load your data
df = pd.read_csv('your_data.csv')

# Clean data
cleaning_agent = DataCleaningAgent(use_ai=True)
df_cleaned = cleaning_agent.clean_data(df)
print(cleaning_agent.get_cleaning_report())

# Visualize data
viz_agent = DataVisualizationAgent()
viz_files = viz_agent.auto_visualize(df_cleaned)
```

#### Option 4: Web Application (Upload & Visualize)

Run a small Flask web app that lets you upload a file via browser and see the cleaned dataset + visualizations:

```bash
python app.py
```

Then open `http://localhost:5000` in your browser, upload a CSV / Excel / JSON / Parquet file, and the agentic workflow will:

- Clean the dataset
- Save a cleaned CSV
- Generate multiple visualizations
- Expose download links and image previews on the web page

## 📁 Supported File Formats

- **CSV** (`.csv`)
- **Excel** (`.xlsx`, `.xls`)
- **JSON** (`.json`)
- **Parquet** (`.parquet`)

## 📂 Output Structure

After running the workflow, you'll get:

```
.
├── cleaned_data/
│   └── your_data_cleaned.csv          # Cleaned dataset
├── visualizations/
│   ├── correlation_heatmap.png        # Correlation analysis
│   ├── distributions.png              # Distribution plots
│   ├── box_plots.png                  # Outlier visualization
│   ├── count_plots.png                # Categorical analysis
│   └── summary_statistics.png         # Statistical summary
└── output/
    └── your_data_workflow_report.json # Complete workflow report
```

## 🎯 What the Agents Do

### Data Cleaning Agent

1. **Analyzes** your data for quality issues
2. **Detects**:
   - Duplicate rows
   - Missing values
   - Outliers (using IQR method)
   - Data type inconsistencies
3. **Cleans**:
   - Removes duplicates
   - Imputes missing values (median for numeric, mode for categorical)
   - Drops columns with >50% missing values
   - Caps outliers at IQR bounds
   - Standardizes column names

### Data Visualization Agent

1. **Analyzes** your data structure
2. **Automatically creates**:
   - Correlation heatmaps (for numeric data)
   - Distribution histograms
   - Box plots for outlier detection
   - Count plots for categorical variables
   - Comparison plots (categorical vs numeric)
   - Summary statistics tables

## 🔧 Configuration

### Disable AI Features

If you want to use only rule-based cleaning (no AI API calls):

```python
workflow = AgenticWorkflow(use_ai=False)
```

### Customize Visualization

```python
viz_agent = DataVisualizationAgent()

# Create specific visualizations
viz_agent.create_correlation_heatmap(df)
viz_agent.create_distribution_plots(df)
viz_agent.create_box_plots(df)
```

## 📊 Example

Check out `example_data.csv` for a sample dataset. Run:

```bash
python agentic_workflow.py
```

This will:
1. Load the example data
2. Analyze data quality
3. Clean the data automatically
4. Generate all appropriate visualizations
5. Save everything to organized folders

## 🛠️ Requirements

All packages are free and open-source:

- `pandas` - Data manipulation
- `numpy` - Numerical operations
- `matplotlib` - Plotting
- `seaborn` - Statistical visualizations
- `openpyxl` - Excel file support
- `pyarrow` - Parquet file support
- `requests` - HTTP requests (for optional AI features)

## 🤝 Contributing

Feel free to extend this workflow! Some ideas:

- Add more data cleaning strategies
- Support more file formats
- Add more visualization types
- Integrate with other free AI APIs
- Add data export options

## 📝 License

This project is completely free and open-source. Use it however you like!

## 🐛 Troubleshooting

**Problem**: Import errors
- **Solution**: Make sure all dependencies are installed: `pip install -r requirements.txt`

**Problem**: AI API not working
- **Solution**: The workflow falls back to rule-based cleaning automatically. AI features are optional.

**Problem**: Visualizations not showing
- **Solution**: Check the `visualizations/` folder. All plots are saved as PNG files.

## 💡 Tips

1. **Large datasets**: The workflow handles large datasets efficiently. For very large files (>1GB), consider sampling first.

2. **Custom cleaning**: You can modify the cleaning logic in `data_cleaning_agent.py` to suit your needs.

3. **Custom visualizations**: Extend `data_visualization_agent.py` to add your own visualization types.

4. **Batch processing**: Run the workflow on multiple files using a loop:

```python
files = ['data1.csv', 'data2.csv', 'data3.csv']
for file in files:
    workflow.run_workflow(input_file=file)
```

## 🎓 Learn More

This workflow demonstrates:
- Agentic AI patterns
- Automated data cleaning pipelines
- Intelligent visualization selection
- End-to-end data science workflows

---

**Made with ❤️ for the data science community**

*100% Free • No API Keys Required • Open Source*
