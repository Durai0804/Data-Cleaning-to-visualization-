"""
Data Visualization Agent - Uses AI to intelligently create visualizations
Automatically selects appropriate chart types based on data characteristics
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional, Any
import warnings
warnings.filterwarnings('ignore')

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


class DataVisualizationAgent:
    """AI-powered agent that creates intelligent visualizations"""
    
    def __init__(self):
        """Initialize the visualization agent"""
        self.visualizations_created = []
        self.output_dir = "visualizations"
        import os
        os.makedirs(self.output_dir, exist_ok=True)
    
    def analyze_data_for_visualization(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze data to determine best visualization strategies
        """
        analysis = {
            'numeric_columns': df.select_dtypes(include=[np.number]).columns.tolist(),
            'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
            'datetime_columns': df.select_dtypes(include=['datetime64']).columns.tolist(),
            'column_cardinality': {col: df[col].nunique() for col in df.columns},
            'suggested_visualizations': []
        }
        
        # Suggest visualizations based on data characteristics
        num_numeric = len(analysis['numeric_columns'])
        num_categorical = len(analysis['categorical_columns'])
        
        if num_numeric >= 2:
            analysis['suggested_visualizations'].append('correlation_heatmap')
            analysis['suggested_visualizations'].append('pairplot')
        
        if num_numeric >= 1:
            analysis['suggested_visualizations'].append('distribution_plots')
            analysis['suggested_visualizations'].append('box_plots')
        
        if num_categorical >= 1:
            analysis['suggested_visualizations'].append('count_plots')
            if num_numeric >= 1:
                analysis['suggested_visualizations'].append('categorical_vs_numeric')
        
        if len(df) > 0 and num_numeric >= 1:
            analysis['suggested_visualizations'].append('summary_statistics')
        
        return analysis
    
    def create_correlation_heatmap(self, df: pd.DataFrame, save_path: Optional[str] = None) -> None:
        """Create correlation heatmap for numeric columns"""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if len(numeric_df.columns) < 2:
            print("Need at least 2 numeric columns for correlation heatmap")
            return
        
        plt.figure(figsize=(12, 8))
        correlation_matrix = numeric_df.corr()
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, 
                   square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('Correlation Heatmap', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/correlation_heatmap.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.visualizations_created.append(save_path)
        print(f"✓ Created correlation heatmap: {save_path}")
    
    def create_distribution_plots(self, df: pd.DataFrame, save_path: Optional[str] = None) -> None:
        """Create distribution plots for numeric columns"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) == 0:
            print("No numeric columns found for distribution plots")
            return
        
        n_cols = min(3, len(numeric_cols))
        n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
        axes = axes.flatten() if n_rows > 1 else [axes] if n_cols == 1 else axes
        
        for idx, col in enumerate(numeric_cols):
            ax = axes[idx]
            df[col].hist(bins=30, ax=ax, edgecolor='black', alpha=0.7)
            ax.set_title(f'Distribution of {col}', fontweight='bold')
            ax.set_xlabel(col)
            ax.set_ylabel('Frequency')
            ax.grid(True, alpha=0.3)
        
        # Hide extra subplots
        for idx in range(len(numeric_cols), len(axes)):
            axes[idx].axis('off')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/distributions.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.visualizations_created.append(save_path)
        print(f"✓ Created distribution plots: {save_path}")
    
    def create_box_plots(self, df: pd.DataFrame, save_path: Optional[str] = None) -> None:
        """Create box plots for numeric columns"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) == 0:
            print("No numeric columns found for box plots")
            return
        
        n_cols = min(3, len(numeric_cols))
        n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
        axes = axes.flatten() if n_rows > 1 else [axes] if n_cols == 1 else axes
        
        for idx, col in enumerate(numeric_cols):
            ax = axes[idx]
            df.boxplot(column=col, ax=ax, grid=True)
            ax.set_title(f'Box Plot: {col}', fontweight='bold')
            ax.set_ylabel(col)
        
        # Hide extra subplots
        for idx in range(len(numeric_cols), len(axes)):
            axes[idx].axis('off')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/box_plots.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.visualizations_created.append(save_path)
        print(f"✓ Created box plots: {save_path}")
    
    def create_count_plots(self, df: pd.DataFrame, max_categories: int = 10, save_path: Optional[str] = None) -> None:
        """Create count plots for categorical columns"""
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if len(categorical_cols) == 0:
            print("No categorical columns found for count plots")
            return
        
        # Filter columns with reasonable cardinality
        categorical_cols = [col for col in categorical_cols 
                          if df[col].nunique() <= max_categories]
        
        if len(categorical_cols) == 0:
            print(f"No categorical columns with ≤{max_categories} unique values")
            return
        
        n_cols = min(2, len(categorical_cols))
        n_rows = (len(categorical_cols) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 6*n_rows))
        axes = axes.flatten() if n_rows > 1 else [axes] if n_cols == 1 else axes
        
        for idx, col in enumerate(categorical_cols):
            ax = axes[idx]
            value_counts = df[col].value_counts().head(max_categories)
            value_counts.plot(kind='bar', ax=ax, color='steelblue', edgecolor='black')
            ax.set_title(f'Value Counts: {col}', fontweight='bold')
            ax.set_xlabel(col)
            ax.set_ylabel('Count')
            ax.tick_params(axis='x', rotation=45)
            ax.grid(True, alpha=0.3, axis='y')
        
        # Hide extra subplots
        for idx in range(len(categorical_cols), len(axes)):
            axes[idx].axis('off')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = f"{self.output_dir}/count_plots.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.visualizations_created.append(save_path)
        print(f"✓ Created count plots: {save_path}")
    
    def create_categorical_vs_numeric(self, df: pd.DataFrame, max_categories: int = 10, save_path: Optional[str] = None) -> None:
        """Create visualizations comparing categorical vs numeric columns"""
        categorical_cols = [col for col in df.select_dtypes(include=['object']).columns 
                           if df[col].nunique() <= max_categories]
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(categorical_cols) == 0 or len(numeric_cols) == 0:
            print("Need both categorical and numeric columns for comparison plots")
            return
        
        # Create one plot per categorical column
        for cat_col in categorical_cols[:3]:  # Limit to 3 categorical columns
            for num_col in numeric_cols[:2]:  # Limit to 2 numeric columns per cat
                fig, axes = plt.subplots(1, 2, figsize=(15, 5))
                
                # Box plot
                df.boxplot(column=num_col, by=cat_col, ax=axes[0], grid=True)
                axes[0].set_title(f'{num_col} by {cat_col}', fontweight='bold')
                axes[0].set_xlabel(cat_col)
                axes[0].set_ylabel(num_col)
                
                # Bar plot (mean)
                means = df.groupby(cat_col)[num_col].mean()
                means.plot(kind='bar', ax=axes[1], color='coral', edgecolor='black')
                axes[1].set_title(f'Mean {num_col} by {cat_col}', fontweight='bold')
                axes[1].set_xlabel(cat_col)
                axes[1].set_ylabel(f'Mean {num_col}')
                axes[1].tick_params(axis='x', rotation=45)
                axes[1].grid(True, alpha=0.3, axis='y')
                
                plt.tight_layout()
                
                save_file = f"{self.output_dir}/cat_vs_num_{cat_col}_{num_col}.png"
                plt.savefig(save_file, dpi=300, bbox_inches='tight')
                plt.close()
                
                self.visualizations_created.append(save_file)
                print(f"✓ Created comparison plot: {save_file}")
    
    def create_summary_statistics(self, df: pd.DataFrame, save_path: Optional[str] = None) -> None:
        """Create a summary statistics table visualization"""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if len(numeric_df.columns) == 0:
            print("No numeric columns for summary statistics")
            return
        
        stats = numeric_df.describe().T
        stats['skewness'] = numeric_df.skew()
        stats['kurtosis'] = numeric_df.kurtosis()
        
        fig, ax = plt.subplots(figsize=(12, max(6, len(stats) * 0.5)))
        ax.axis('tight')
        ax.axis('off')
        
        table = ax.table(cellText=stats.round(2).values,
                        rowLabels=stats.index,
                        colLabels=stats.columns,
                        cellLoc='center',
                        loc='center',
                        bbox=[0, 0, 1, 1])
        
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 2)
        
        # Style the header
        for i in range(len(stats.columns)):
            table[(0, i)].set_facecolor('#4CAF50')
            table[(0, i)].set_text_props(weight='bold', color='white')
        
        plt.title('Summary Statistics', fontsize=16, fontweight='bold', pad=20)
        
        if save_path is None:
            save_path = f"{self.output_dir}/summary_statistics.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.visualizations_created.append(save_path)
        print(f"✓ Created summary statistics: {save_path}")
    
    def auto_visualize(self, df: pd.DataFrame) -> List[str]:
        """
        Automatically create all appropriate visualizations based on data analysis
        
        Returns:
            List of paths to created visualization files
        """
        print("\n" + "="*60)
        print("Starting Automatic Data Visualization")
        print("="*60)
        
        analysis = self.analyze_data_for_visualization(df)
        
        print(f"\nData Analysis:")
        print(f"  - Numeric columns: {len(analysis['numeric_columns'])}")
        print(f"  - Categorical columns: {len(analysis['categorical_columns'])}")
        print(f"\nCreating visualizations...\n")
        
        # Create visualizations based on suggestions
        if 'correlation_heatmap' in analysis['suggested_visualizations']:
            self.create_correlation_heatmap(df)
        
        if 'distribution_plots' in analysis['suggested_visualizations']:
            self.create_distribution_plots(df)
        
        if 'box_plots' in analysis['suggested_visualizations']:
            self.create_box_plots(df)
        
        if 'count_plots' in analysis['suggested_visualizations']:
            self.create_count_plots(df)
        
        if 'categorical_vs_numeric' in analysis['suggested_visualizations']:
            self.create_categorical_vs_numeric(df)
        
        if 'summary_statistics' in analysis['suggested_visualizations']:
            self.create_summary_statistics(df)
        
        print(f"\n{'='*60}")
        print(f"Visualization Complete! Created {len(self.visualizations_created)} visualizations")
        print(f"{'='*60}\n")
        
        return self.visualizations_created
