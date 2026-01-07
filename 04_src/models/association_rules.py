"""
Association rules and market basket analysis algorithms
"""

import pandas as pd
import numpy as np
from itertools import combinations
from typing import List, Dict, Tuple
import sys
import os

# Add config to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '07_config'))
from config import ANALYSIS_CONFIG

class MarketBasketAnalyzer:
    """
    Market Basket Analysis with association rules
    """
    
    def __init__(self, min_support=0.01, min_confidence=0.3, min_lift=1.0):
        self.min_support = min_support
        self.min_confidence = min_confidence  
        self.min_lift = min_lift
        self.transactions = None
        self.frequent_itemsets = None
        self.association_rules = None
    
    def fit(self, transactions: List[List[str]]) -> None:
        """
        Fit the analyzer to transaction data
        
        Parameters:
        -----------
        transactions : List[List[str]]
            List of transactions, each containing list of items
        """
        self.transactions = transactions
        self.total_transactions = len(transactions)
        print(f"📊 Loaded {self.total_transactions} transactions")
    
    def find_frequent_items(self, min_support: float = None) -> Dict[str, float]:
        """
        Find items that meet minimum support threshold
        
        Parameters:
        -----------
        min_support : float
            Minimum support threshold (optional)
            
        Returns:
        --------
        Dict[str, float]
            Dictionary of frequent items with their support values
        """
        if min_support is None:
            min_support = self.min_support
        
        # Count item frequencies
        item_counts = {}
        for transaction in self.transactions:
            for item in transaction:
                item_counts[item] = item_counts.get(item, 0) + 1
        
        # Calculate support and filter
        frequent_items = {}
        for item, count in item_counts.items():
            support = count / self.total_transactions
            if support >= min_support:
                frequent_items[item] = support
        
        print(f"🔍 Found {len(frequent_items)} frequent items (support >= {min_support})")
        return frequent_items
    
    def find_frequent_pairs(self, min_support: float = None) -> Dict[Tuple[str, str], float]:
        """
        Find frequent item pairs
        
        Parameters:
        -----------
        min_support : float
            Minimum support threshold (optional)
            
        Returns:
        --------
        Dict[Tuple[str, str], float]
            Dictionary of frequent pairs with their support values
        """
        if min_support is None:
            min_support = self.min_support
        
        # Count pair frequencies
        pair_counts = {}
        for transaction in self.transactions:
            if len(transaction) >= 2:
                for pair in combinations(transaction, 2):
                    sorted_pair = tuple(sorted(pair))
                    pair_counts[sorted_pair] = pair_counts.get(sorted_pair, 0) + 1
        
        # Calculate support and filter
        frequent_pairs = {}
        for pair, count in pair_counts.items():
            support = count / self.total_transactions
            if support >= min_support:
                frequent_pairs[pair] = support
        
        print(f"🔍 Found {len(frequent_pairs)} frequent pairs (support >= {min_support})")
        return frequent_pairs
    
    def generate_association_rules(self, frequent_items: Dict, frequent_pairs: Dict) -> List[Dict]:
        """
        Generate association rules from frequent itemsets
        
        Parameters:
        -----------
        frequent_items : Dict
            Frequent individual items
        frequent_pairs : Dict
            Frequent item pairs
            
        Returns:
        --------
        List[Dict]
            List of association rules with metrics
        """
        rules = []
        
        for (item_a, item_b), pair_support in frequent_pairs.items():
            # Rule: A -> B
            if item_a in frequent_items:
                confidence_a_to_b = pair_support / frequent_items[item_a]
                lift_a_to_b = confidence_a_to_b / frequent_items[item_b]
                
                if confidence_a_to_b >= self.min_confidence and lift_a_to_b >= self.min_lift:
                    rules.append({
                        'antecedent': item_a,
                        'consequent': item_b,
                        'support': pair_support,
                        'confidence': confidence_a_to_b,
                        'lift': lift_a_to_b
                    })
            
            # Rule: B -> A  
            if item_b in frequent_items:
                confidence_b_to_a = pair_support / frequent_items[item_b]
                lift_b_to_a = confidence_b_to_a / frequent_items[item_a]
                
                if confidence_b_to_a >= self.min_confidence and lift_b_to_a >= self.min_lift:
                    rules.append({
                        'antecedent': item_b,
                        'consequent': item_a,
                        'support': pair_support,
                        'confidence': confidence_b_to_a,
                        'lift': lift_b_to_a
                    })
        
        # Sort by lift (descending)
        rules = sorted(rules, key=lambda x: x['lift'], reverse=True)
        
        print(f"📋 Generated {len(rules)} association rules")
        return rules
    
    def analyze(self) -> Dict:
        """
        Perform complete market basket analysis
        
        Returns:
        --------
        Dict
            Analysis results including items, pairs, and rules
        """
        if self.transactions is None:
            raise ValueError("Must fit data first using fit() method")
        
        print("🚀 Starting Market Basket Analysis...")
        
        # Find frequent items and pairs
        frequent_items = self.find_frequent_items()
        frequent_pairs = self.find_frequent_pairs()
        
        # Generate association rules
        association_rules = self.generate_association_rules(frequent_items, frequent_pairs)
        
        # Store results
        self.frequent_itemsets = frequent_items
        self.association_rules = association_rules
        
        results = {
            'frequent_items': frequent_items,
            'frequent_pairs': frequent_pairs,
            'association_rules': association_rules,
            'total_transactions': self.total_transactions,
            'analysis_config': {
                'min_support': self.min_support,
                'min_confidence': self.min_confidence,
                'min_lift': self.min_lift
            }
        }
        
        print("✅ Market Basket Analysis completed!")
        return results
    
    def get_recommendations(self, item: str, top_n: int = 5) -> List[Dict]:
        """
        Get product recommendations for a given item
        
        Parameters:
        -----------
        item : str
            Input item
        top_n : int
            Number of recommendations to return
            
        Returns:
        --------
        List[Dict]
            Top recommendations with metrics
        """
        if self.association_rules is None:
            raise ValueError("Must run analyze() first")
        
        recommendations = [
            rule for rule in self.association_rules 
            if rule['antecedent'] == item
        ]
        
        return recommendations[:top_n]