"""
Visualization utilities for Market Basket Analysis
"""

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import sys
import os

# Add config to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '07_config'))
from config import VIZ_CONFIG, OUTPUT_CONFIG

# Set style
plt.style.use('whitegrid')
sns.set_palette(VIZ_CONFIG['color_palette'])

def plot_top_products(product_counts: Dict, top_n: int = 15, save: bool = True) -> None:
    """
    Create horizontal bar plot of top products
    
    Parameters:
    -----------
    product_counts : Dict
        Dictionary of product counts
    top_n : int
        Number of top products to display
    save : bool
        Whether to save the figure
    """
    # Get top products
    top_products = dict(sorted(product_counts.items(), key=lambda x: x[1], reverse=True)[:top_n])
    
    # Create plot
    plt.figure(figsize=VIZ_CONFIG['figure_size'])
    products = list(top_products.keys())
    counts = list(top_products.values())
    
    bars = plt.barh(products, counts, color=sns.color_palette(VIZ_CONFIG['color_palette'], len(products)))
    
    # Styling
    plt.title(f'Top {top_n} Most Popular Products', fontsize=16, fontweight='bold')
    plt.xlabel('Frequency', fontsize=12)
    plt.ylabel('Products', fontsize=12)
    
    # Add value labels
    for i, (bar, count) in enumerate(zip(bars, counts)):
        plt.text(count + 0.1, i, str(count), va='center', fontweight='bold')
    
    plt.tight_layout()
    
    if save:
        save_path = os.path.join(OUTPUT_CONFIG['figures_path'], 'top_products.png')
        plt.savefig(save_path, dpi=VIZ_CONFIG['dpi'], bbox_inches='tight')
        print(f"📊 Top products chart saved to: {save_path}")
    
    plt.show()

def create_cooccurrence_heatmap(cooccurrence_matrix: pd.DataFrame, top_n: int = 10, save: bool = True) -> None:
    """
    Create heatmap of product co-occurrences
    
    Parameters:
    -----------
    cooccurrence_matrix : pd.DataFrame
        Co-occurrence matrix
    top_n : int
        Number of top products to include
    save : bool
        Whether to save the figure
    """
    # Select top products
    top_products = cooccurrence_matrix.sum().nlargest(top_n).index
    matrix_subset = cooccurrence_matrix.loc[top_products, top_products]
    
    # Create heatmap
    plt.figure(figsize=(12, 10))
    mask = np.triu(np.ones_like(matrix_subset, dtype=bool))
    
    sns.heatmap(
        matrix_subset, 
        mask=mask,
        annot=True, 
        fmt='d',
        cmap=VIZ_CONFIG['color_palette'],
        square=True,
        cbar_kws={'label': 'Co-occurrence Frequency'}
    )
    
    plt.title('Product Co-occurrence Heatmap', fontsize=16, fontweight='bold')
    plt.xlabel('Products', fontsize=12)
    plt.ylabel('Products', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    
    if save:
        save_path = os.path.join(OUTPUT_CONFIG['figures_path'], 'cooccurrence_heatmap.png')
        plt.savefig(save_path, dpi=VIZ_CONFIG['dpi'], bbox_inches='tight')
        print(f"📊 Co-occurrence heatmap saved to: {save_path}")
    
    plt.show()

def create_dashboard_summary(stats: Dict, save: bool = True) -> go.Figure:
    """
    Create interactive dashboard summary with key metrics
    
    Parameters:
    -----------
    stats : Dict
        Dictionary of key statistics
    save : bool
        Whether to save the HTML file
        
    Returns:
    --------
    go.Figure
        Plotly figure object
    """
    # Create subplots
    fig = go.Figure()
    
    # Add metric cards
    metrics = [
        ('Total Transactions', stats['total_transactions'], '#1f77b4'),
        ('Unique Products', stats['unique_products'], '#ff7f0e'),
        ('Total Items', stats['total_items'], '#2ca02c'),
        ('Avg Items/Transaction', stats['avg_items_per_transaction'], '#d62728')
    ]
    
    # Create metric display
    for i, (label, value, color) in enumerate(metrics):
        fig.add_trace(go.Indicator(
            mode = "number+delta",
            value = value,
            title = {"text": label},
            domain = {'row': i//2, 'column': i%2}
        ))
    
    fig.update_layout(
        title="Market Basket Analysis - Key Metrics Dashboard",
        grid = {'rows': 2, 'columns': 2, 'pattern': "independent"},
        height=600,
        font=dict(size=14)
    )
    
    if save:
        save_path = os.path.join(OUTPUT_CONFIG['figures_path'], 'dashboard_summary.html')
        fig.write_html(save_path)
        print(f"📊 Dashboard summary saved to: {save_path}")
    
    return fig

def save_all_figures(figures_dict: Dict) -> None:
    """
    Save all generated figures to the figures directory
    
    Parameters:
    -----------
    figures_dict : Dict
        Dictionary of figure names and objects
    """
    for name, fig in figures_dict.items():
        save_path = os.path.join(OUTPUT_CONFIG['figures_path'], f"{name}.png")
        fig.savefig(save_path, dpi=VIZ_CONFIG['dpi'], bbox_inches='tight')
        print(f"💾 {name} saved to: {save_path}")