import pandas as pd
import numpy as np
from collections import defaultdict, Counter
import re
from itertools import cycle

def enhanced_categorize_product(name, main_category):
    """Categorize products based on name and main_category using pattern matching."""
    text = (str(name) + ' ' + str(main_category)).lower()
    categories = set()
    category_patterns = {
        'cocoon': ['кокон', 'cocoon'], 
        'swing': ['качел', 'swing'],
        'stroller': ['коляск', 'stroller'], 
        'car_seat': ['автокресл'],
        'playpen': ['манеж'], 
        'chair': ['стул'], 
        'toy': ['игр'],
        'cradle': ['люльк'], 
        'electric': ['электр', '4moms']
    }
    for category, patterns in category_patterns.items():
        if any(pattern in text for pattern in patterns):
            categories.add(category)
    if not categories: 
        categories.add('general')
    return list(categories)

class MaximumCoverageRecommender:
    """
    Maximum Coverage Recommender Algorithm.
    
    Balances session relevance with catalog coverage by:
    1. Prioritizing products matching session intent categories
    2. Cycling through less-frequently recommended items
    3. Preventing over-recommendation of popular items
    """
    
    def __init__(self, products_df, category_products):
        """
        Initialize the recommender.
        
        Args:
            products_df: DataFrame with product information
            category_products: Dict mapping categories to list of product_ids
        """
        self.products_df = products_df
        self.all_products = products_df['product_id'].tolist()
        self.category_products = category_products
        
        # Create cycle iterators for each category (shuffled order)
        self.category_cycles = {}
        for category, products in category_products.items():
            shuffled = np.random.permutation(products).tolist()
            self.category_cycles[category] = cycle(shuffled)
        
        # Track usage statistics
        self.product_usage = Counter()
        self.category_usage = Counter()
        
    def select_products(self, session_id, session_categories, n=6):
        """
        Select top n products for a given session.
        
        Args:
            session_id: Unique session identifier
            session_categories: List of categories extracted from session
            n: Number of products to recommend (default: 6)
            
        Returns:
            List of recommended product_ids
        """
        selected_products = []
        used_categories = set()
        
        # Phase 1: Try to match session categories
        if session_categories:
            for category in session_categories[:3]:
                if category in self.category_cycles:
                    cycle_iter = self.category_cycles[category]
                    for _ in range(10):
                        product = next(cycle_iter)
                        if self.product_usage[product] < 2 or len(selected_products) < 2:
                            selected_products.append(product)
                            used_categories.add(category)
                            break
                if len(selected_products) >= 2: 
                    break
        
        # Phase 2: Fill remaining with least used products
        if len(selected_products) < n:
            sorted_products = sorted(self.all_products, key=lambda x: self.product_usage[x])
            for product in sorted_products:
                if product not in selected_products:
                    selected_products.append(product)
                    if len(selected_products) >= n: 
                        break
                    
        # Update usage statistics
        for product in selected_products: 
            self.product_usage[product] += 1
        
        return selected_products[:n]
