"""
Sales Data Preprocessing Module

This module provides comprehensive data preprocessing functions for the sales dataset,
including data cleaning, feature engineering, and data validation.

Author: Data Analytics Team
Date: 2024
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


class SalesDataPreprocessor:
    """
    A comprehensive data preprocessing class for sales data analysis.
    
    This class handles data cleaning, feature engineering, and data validation
    for sales datasets to prepare them for analysis and modeling.
    """
    
    def __init__(self, data_path=None, encoding='latin-1'):
        """
        Initialize the preprocessor.
        
        Parameters:
        -----------
        data_path : str, optional
            Path to the CSV file. If None, data must be loaded separately.
        encoding : str, default 'latin-1'
            Encoding for reading the CSV file.
        """
        self.data_path = data_path
        self.encoding = encoding
        self.df = None
        self.processed_df = None
        
    def load_data(self, data_path=None):
        """
        Load data from CSV file.
        
        Parameters:
        -----------
        data_path : str, optional
            Path to the CSV file. If None, uses the path from initialization.
            
        Returns:
        --------
        pd.DataFrame
            Loaded dataset
        """
        if data_path is None:
            data_path = self.data_path
            
        if data_path is None:
            raise ValueError("No data path provided")
            
        try:
            self.df = pd.read_csv(data_path, encoding=self.encoding)
            print(f"Data loaded successfully: {self.df.shape}")
            return self.df
        except Exception as e:
            print(f"Error loading data: {e}")
            raise
    
    def assess_data_quality(self):
        """
        Assess the quality of the loaded dataset.
        
        Returns:
        --------
        dict
            Dictionary containing data quality metrics
        """
        if self.df is None:
            raise ValueError("No data loaded. Please load data first.")
            
        quality_report = {
            'shape': self.df.shape,
            'memory_usage_mb': self.df.memory_usage(deep=True).sum() / 1024**2,
            'missing_values': self.df.isnull().sum().to_dict(),
            'missing_percentage': (self.df.isnull().sum() / len(self.df) * 100).to_dict(),
            'duplicate_rows': self.df.duplicated().sum(),
            'data_types': self.df.dtypes.to_dict(),
            'numeric_columns': self.df.select_dtypes(include=[np.number]).columns.tolist(),
            'categorical_columns': self.df.select_dtypes(include=['object']).columns.tolist()
        }
        
        return quality_report
    
    def clean_data(self):
        """
        Clean the dataset by handling missing values and duplicates.
        
        Returns:
        --------
        pd.DataFrame
            Cleaned dataset
        """
        if self.df is None:
            raise ValueError("No data loaded. Please load data first.")
            
        df_clean = self.df.copy()
        
        # Remove duplicate rows
        initial_rows = len(df_clean)
        df_clean = df_clean.drop_duplicates()
        removed_duplicates = initial_rows - len(df_clean)
        
        # Handle missing values
        missing_before = df_clean.isnull().sum().sum()
        
        # Fill missing values in categorical columns with 'Unknown'
        categorical_cols = df_clean.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if df_clean[col].isnull().sum() > 0:
                df_clean[col] = df_clean[col].fillna('Unknown')
        
        # Fill missing values in numeric columns with median
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df_clean[col].isnull().sum() > 0:
                df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        
        missing_after = df_clean.isnull().sum().sum()
        
        print(f"Data cleaning completed:")
        print(f"- Removed {removed_duplicates} duplicate rows")
        print(f"- Filled {missing_before - missing_after} missing values")
        print(f"- Final dataset shape: {df_clean.shape}")
        
        self.df = df_clean
        return df_clean
    
    def engineer_features(self):
        """
        Create new features for enhanced analysis.
        
        Returns:
        --------
        pd.DataFrame
            Dataset with engineered features
        """
        if self.df is None:
            raise ValueError("No data loaded. Please load data first.")
            
        df_features = self.df.copy()
        
        # Convert ORDERDATE to datetime
        df_features['ORDERDATE'] = pd.to_datetime(df_features['ORDERDATE'])
        
        # Time-based features
        df_features['YEAR'] = df_features['ORDERDATE'].dt.year
        df_features['MONTH'] = df_features['ORDERDATE'].dt.month
        df_features['QUARTER'] = df_features['ORDERDATE'].dt.quarter
        df_features['DAY_OF_WEEK'] = df_features['ORDERDATE'].dt.day_name()
        df_features['MONTH_NAME'] = df_features['ORDERDATE'].dt.month_name()
        df_features['DAY_OF_MONTH'] = df_features['ORDERDATE'].dt.day
        df_features['WEEK_OF_YEAR'] = df_features['ORDERDATE'].dt.isocalendar().week
        
        # Business metrics
        df_features['PROFIT_MARGIN'] = ((df_features['PRICEEACH'] - (df_features['MSRP'] * 0.6)) / 
                                       df_features['PRICEEACH']) * 100
        df_features['PROFIT'] = df_features['SALES'] * (df_features['PROFIT_MARGIN'] / 100)
        df_features['DISCOUNT_PERCENTAGE'] = ((df_features['MSRP'] - df_features['PRICEEACH']) / 
                                            df_features['MSRP']) * 100
        
        # Customer segmentation features
        df_features['CUSTOMER_TIER'] = pd.cut(df_features['SALES'], 
                                            bins=[0, 1000, 5000, float('inf')], 
                                            labels=['Small', 'Medium', 'Large'])
        
        # Product performance features
        df_features['PRICE_RANGE'] = pd.cut(df_features['PRICEEACH'], 
                                          bins=[0, 50, 100, 200, float('inf')], 
                                          labels=['Low', 'Medium', 'High', 'Premium'])
        
        # Geographic features
        df_features['REGION'] = df_features['TERRITORY'].map({
            'NA': 'North America',
            'EMEA': 'Europe, Middle East, Africa',
            'APAC': 'Asia Pacific'
        })
        
        # Seasonal features
        df_features['SEASON'] = df_features['MONTH'].map({
            12: 'Winter', 1: 'Winter', 2: 'Winter',
            3: 'Spring', 4: 'Spring', 5: 'Spring',
            6: 'Summer', 7: 'Summer', 8: 'Summer',
            9: 'Fall', 10: 'Fall', 11: 'Fall'
        })
        
        # Performance indicators
        df_features['HIGH_VALUE_ORDER'] = (df_features['SALES'] > df_features['SALES'].quantile(0.8)).astype(int)
        df_features['HIGH_MARGIN_ORDER'] = (df_features['PROFIT_MARGIN'] > df_features['PROFIT_MARGIN'].quantile(0.8)).astype(int)
        
        print(f"Feature engineering completed. Added {len(df_features.columns) - len(self.df.columns)} new features.")
        
        self.processed_df = df_features
        return df_features
    
    def validate_data(self):
        """
        Validate the processed data for consistency and quality.
        
        Returns:
        --------
        dict
            Validation results
        """
        if self.processed_df is None:
            raise ValueError("No processed data available. Please run feature engineering first.")
            
        validation_results = {
            'total_records': len(self.processed_df),
            'date_range': {
                'start': self.processed_df['ORDERDATE'].min(),
                'end': self.processed_df['ORDERDATE'].max()
            },
            'sales_summary': {
                'total_sales': self.processed_df['SALES'].sum(),
                'avg_sales': self.processed_df['SALES'].mean(),
                'min_sales': self.processed_df['SALES'].min(),
                'max_sales': self.processed_df['SALES'].max()
            },
            'data_consistency': {
                'negative_sales': (self.processed_df['SALES'] < 0).sum(),
                'negative_profit_margin': (self.processed_df['PROFIT_MARGIN'] < 0).sum(),
                'invalid_dates': self.processed_df['ORDERDATE'].isnull().sum()
            },
            'unique_counts': {
                'customers': self.processed_df['CUSTOMERNAME'].nunique(),
                'products': self.processed_df['PRODUCTCODE'].nunique(),
                'countries': self.processed_df['COUNTRY'].nunique(),
                'product_lines': self.processed_df['PRODUCTLINE'].nunique()
            }
        }
        
        return validation_results
    
    def get_processed_data(self):
        """
        Get the processed dataset.
        
        Returns:
        --------
        pd.DataFrame
            Processed dataset
        """
        if self.processed_df is None:
            raise ValueError("No processed data available. Please run preprocessing pipeline first.")
        return self.processed_df
    
    def save_processed_data(self, output_path):
        """
        Save the processed data to a CSV file.
        
        Parameters:
        -----------
        output_path : str
            Path where to save the processed data
        """
        if self.processed_df is None:
            raise ValueError("No processed data available. Please run preprocessing pipeline first.")
            
        self.processed_df.to_csv(output_path, index=False, encoding='utf-8')
        print(f"Processed data saved to: {output_path}")
    
    def run_full_pipeline(self, data_path=None, output_path=None):
        """
        Run the complete preprocessing pipeline.
        
        Parameters:
        -----------
        data_path : str, optional
            Path to the input CSV file
        output_path : str, optional
            Path to save the processed data
            
        Returns:
        --------
        pd.DataFrame
            Fully processed dataset
        """
        print("Starting data preprocessing pipeline...")
        
        # Load data
        self.load_data(data_path)
        
        # Assess data quality
        quality_report = self.assess_data_quality()
        print(f"\nData Quality Assessment:")
        print(f"- Dataset shape: {quality_report['shape']}")
        print(f"- Memory usage: {quality_report['memory_usage_mb']:.2f} MB")
        print(f"- Missing values: {sum(quality_report['missing_values'].values())}")
        print(f"- Duplicate rows: {quality_report['duplicate_rows']}")
        
        # Clean data
        self.clean_data()
        
        # Engineer features
        self.engineer_features()
        
        # Validate data
        validation_results = self.validate_data()
        print(f"\nData Validation Results:")
        print(f"- Total records: {validation_results['total_records']:,}")
        print(f"- Date range: {validation_results['date_range']['start']} to {validation_results['date_range']['end']}")
        print(f"- Total sales: ${validation_results['sales_summary']['total_sales']:,.2f}")
        print(f"- Unique customers: {validation_results['unique_counts']['customers']:,}")
        print(f"- Unique products: {validation_results['unique_counts']['products']:,}")
        
        # Save processed data if path provided
        if output_path:
            self.save_processed_data(output_path)
        
        print("\nData preprocessing pipeline completed successfully!")
        return self.processed_df


def main():
    """
    Main function to demonstrate the preprocessing pipeline.
    """
    # Initialize preprocessor
    preprocessor = SalesDataPreprocessor()
    
    # Run full pipeline
    try:
        processed_data = preprocessor.run_full_pipeline(
            data_path='data/sales_data_sample.csv',
            output_path='data/processed_sales_data.csv'
        )
        
        print(f"\nProcessed dataset shape: {processed_data.shape}")
        print(f"Processed dataset columns: {list(processed_data.columns)}")
        
    except Exception as e:
        print(f"Error in preprocessing pipeline: {e}")


if __name__ == "__main__":
    main()
