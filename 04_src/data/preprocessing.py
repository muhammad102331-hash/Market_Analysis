"""
Data processing utilities for Market Basket Analysis
"""

import pandas as pd
import numpy as np
from typing import List, Tuple, Dict
import sys
import os

# Add config to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '07_config'))
from config import DATA_SETTINGS

def load_raw_data(filename: str) -> pd.DataFrame:
    """
    Load raw transaction data from CSV file
    
    Parameters:
    -----------
    filename : str
        Name of the CSV file in raw data directory
        
    Returns:
    --------
    pd.DataFrame
        Raw transaction data
    """
    file_path = os.path.join(DATA_SETTINGS['raw_data_path'], filename)
    df = pd.read_csv(file_path, encoding=DATA_SETTINGS['file_encoding'])
    return df

def clean_transaction_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and preprocess transaction data
    
    Parameters:
    -----------
    df : pd.DataFrame
        Raw transaction dataframe
        
    Returns:
    --------
    pd.DataFrame
        Cleaned transaction dataframe
    """
    # Remove duplicates
    df_clean = df.drop_duplicates()
    
    # Handle missing values
    df_clean = df_clean.dropna(how='all')  # Remove completely empty rows
    
    # Rename columns for consistency
    new_columns = [f'item_{i+1}' for i in range(len(df_clean.columns))]
    df_clean.columns = new_columns
    
    print(f"✅ Data cleaned successfully!")
    print(f"📊 Original shape: {df.shape}")
    print(f"📊 Cleaned shape: {df_clean.shape}")
    print(f"🔄 Removed {len(df) - len(df_clean)} duplicate/empty rows")
    
    return df_clean

def extract_all_products(df: pd.DataFrame) -> List[str]:
    """
    Extract all unique products from transaction data
    
    Parameters:
    -----------
    df : pd.DataFrame
        Transaction dataframe
        
    Returns:
    --------
    List[str]
        List of all unique products
    """
    all_products = []
    for row in df.values:
        products = [str(item) for item in row if pd.notna(item)]
        all_products.extend(products)
    
    unique_products = list(set(all_products))
    return unique_products

def save_processed_data(df: pd.DataFrame, filename: str) -> None:
    """
    Save processed data to processed directory
    
    Parameters:
    -----------
    df : pd.DataFrame
        Processed dataframe
    filename : str
        Output filename
    """
    output_path = os.path.join(DATA_SETTINGS['processed_data_path'], filename)
    df.to_csv(output_path, index=False, encoding=DATA_SETTINGS['file_encoding'])
    print(f"💾 Processed data saved to: {output_path}")

def get_transaction_stats(df: pd.DataFrame) -> Dict:
    """
    Calculate basic transaction statistics
    
    Parameters:
    -----------
    df : pd.DataFrame
        Transaction dataframe
        
    Returns:
    --------
    Dict
        Dictionary of statistics
    """
    total_transactions = len(df)
    all_products = extract_all_products(df)
    unique_products = len(set(all_products))
    avg_items_per_transaction = len(all_products) / total_transactions
    
    stats = {
        'total_transactions': total_transactions,
        'unique_products': unique_products,
        'total_items': len(all_products),
        'avg_items_per_transaction': round(avg_items_per_transaction, 2)
    }
    
    return stats