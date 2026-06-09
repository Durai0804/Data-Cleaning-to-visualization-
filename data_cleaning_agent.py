"""
Data Cleaning Agent - Uses AI to intelligently clean datasets
Uses free Hugging Face Inference API for decision-making
"""

import pandas as pd
import numpy as np
import requests
import json
from typing import Dict, List, Tuple, Any
import warnings
warnings.filterwarnings('ignore')


class DataCleaningAgent:
    """AI-powered agent that analyzes and cleans data automatically"""
    
    def __init__(self, use_ai: bool = True):
        """
        Initialize the data cleaning agent
        
        Args:
            use_ai: Whether to use AI for decision-making (uses free Hugging Face API)
        """
        self.use_ai = use_ai
        self.cleaning_log = []
        
    def _call_ai_api(self, prompt: str) -> str:
        """
        Call free Hugging Face Inference API for AI assistance
        Falls back to rule-based if API fails
        """
        if not self.use_ai:
            return ""
        
        try:
            # Using Hugging Face's free inference API (no key required for some models)
            # Using a small, fast model that's free to use
            API_URL = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
            
            headers = {"Content-Type": "application/json"}
            payload = {
                "inputs": prompt[:500],  # Limit input size
                "parameters": {"max_length": 100}
            }
            
            response = requests.post(API_URL, headers=headers, json=payload, timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                return str(result)
            else:
                return ""
        except Exception as e:
            # Fallback to rule-based cleaning
            return ""
    
    def analyze_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze data quality and identify issues
        """
        analysis = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'duplicate_rows': df.duplicated().sum(),
            'data_types': df.dtypes.astype(str).to_dict(),
            'numeric_columns': df.select_dtypes(include=[np.number]).columns.tolist(),
            'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
            'outliers_detected': {},
            'suggested_actions': []
        }
        
        # Detect outliers in numeric columns
        for col in analysis['numeric_columns']:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            outliers = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            if outliers > 0:
                analysis['outliers_detected'][col] = outliers
        
        # Generate suggestions
        if analysis['duplicate_rows'] > 0:
            analysis['suggested_actions'].append('remove_duplicates')
        
        missing_pct = {k: v/len(df)*100 for k, v in analysis['missing_values'].items() if v > 0}
        for col, pct in missing_pct.items():
            if pct > 50:
                analysis['suggested_actions'].append(f'drop_column:{col}')
            elif pct > 0:
                analysis['suggested_actions'].append(f'impute:{col}')
        
        if len(analysis['outliers_detected']) > 0:
            analysis['suggested_actions'].append('handle_outliers')
        
        return analysis
    
    def clean_data(self, df: pd.DataFrame, auto_mode: bool = True) -> pd.DataFrame:
        """
        Clean data using AI-guided decisions
        
        Args:
            df: Input dataframe
            auto_mode: If True, automatically applies cleaning steps
            
        Returns:
            Cleaned dataframe
        """
        cleaned_df = df.copy()
        
        # Step 1: Analyze data quality
        self.cleaning_log.append("Starting data quality analysis...")
        analysis = self.analyze_data_quality(cleaned_df)
        self.cleaning_log.append(f"Found {analysis['duplicate_rows']} duplicate rows")
        self.cleaning_log.append(f"Found missing values in {len([k for k, v in analysis['missing_values'].items() if v > 0])} columns")
        
        if not auto_mode:
            return cleaned_df, analysis
        
        # Step 2: Remove duplicates
        if 'remove_duplicates' in analysis['suggested_actions']:
            initial_rows = len(cleaned_df)
            cleaned_df = cleaned_df.drop_duplicates()
            removed = initial_rows - len(cleaned_df)
            self.cleaning_log.append(f"Removed {removed} duplicate rows")
        
        # Step 3: Handle missing values
        for action in analysis['suggested_actions']:
            if action.startswith('drop_column:'):
                col = action.split(':')[1]
                if col in cleaned_df.columns:
                    cleaned_df = cleaned_df.drop(columns=[col])
                    self.cleaning_log.append(f"Dropped column '{col}' (too many missing values)")
            
            elif action.startswith('impute:'):
                col = action.split(':')[1]
                if col in cleaned_df.columns:
                    if col in analysis['numeric_columns']:
                        # Use median for numeric columns
                        cleaned_df[col].fillna(cleaned_df[col].median(), inplace=True)
                        self.cleaning_log.append(f"Imputed missing values in '{col}' with median")
                    else:
                        # Use mode for categorical columns
                        mode_value = cleaned_df[col].mode()[0] if len(cleaned_df[col].mode()) > 0 else 'Unknown'
                        cleaned_df[col].fillna(mode_value, inplace=True)
                        self.cleaning_log.append(f"Imputed missing values in '{col}' with mode")
        
        # Step 4: Handle outliers (cap at IQR bounds)
        if 'handle_outliers' in analysis['suggested_actions']:
            for col in analysis['outliers_detected'].keys():
                Q1 = cleaned_df[col].quantile(0.25)
                Q3 = cleaned_df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers_count = ((cleaned_df[col] < lower_bound) | (cleaned_df[col] > upper_bound)).sum()
                cleaned_df[col] = cleaned_df[col].clip(lower=lower_bound, upper=upper_bound)
                self.cleaning_log.append(f"Capped {outliers_count} outliers in '{col}'")
        
        # Step 5: Standardize column names
        cleaned_df.columns = cleaned_df.columns.str.strip().str.lower().str.replace(' ', '_')
        self.cleaning_log.append("Standardized column names")
        
        # Step 6: Remove leading/trailing whitespace from string columns
        for col in cleaned_df.select_dtypes(include=['object']).columns:
            cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
        
        self.cleaning_log.append("Data cleaning completed!")
        
        return cleaned_df
    
    def get_cleaning_report(self) -> str:
        """Get a summary report of all cleaning actions"""
        return "\n".join(self.cleaning_log)
