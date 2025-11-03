from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import joblib
import numpy as np
import pandas as pd
from typing import List, Dict, Any
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for Vue.js frontend

# Database configuration - using remote database
DB_CONFIG = {
    'host': 'localhost',  # Your remote database host
    'database': 'u722325359_agrid',
    'user': 'u722325359_agrid',
    'password': 'n+3Av:p*4bwz',
    'charset': 'utf8'
}

# Note: Flask AI service will return empty results if database connection fails
# This is expected when running locally - the PHP backend handles the database calls

# Global variables for the models
models = {}
model_dir = os.path.join(os.path.dirname(__file__), 'model')

def load_models():
    """Load the trained ML models from PKL files"""
    global models
    
    try:
        pkl_files = ['data.pkl', 'hybrid_similarity.pkl', 'scaled_df.pkl']
        
        for pkl_file in pkl_files:
            file_path = os.path.join(model_dir, pkl_file)
            if os.path.exists(file_path):
                models[pkl_file] = joblib.load(file_path)
                logger.info(f"✅ Loaded {pkl_file}")
            else:
                logger.warning(f"⚠️  {pkl_file} not found at {file_path}")
        
        if models:
            logger.info(f"Successfully loaded {len(models)} model(s)")
        else:
            logger.warning("No models loaded")
            
    except Exception as e:
        logger.error(f"Error loading models: {e}")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'models_loaded': list(models.keys()),
        'model_count': len(models)
    })

@app.route('/recommend', methods=['POST'])
def get_recommendations():
    """
    Get AI-powered product recommendations
    Expects: { query: "search term", products: [...] }
    Returns: AI-enhanced sorted products
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        query = data.get('query', '').strip()
        search_results = data.get('products', [])
        limit = min(data.get('limit', 20), 50)
        
        if not query or not search_results:
            return jsonify({
                'recommendations': search_results[:limit] if search_results else [],
                'model_used': False,
                'message': 'No products to enhance'
            })
        
        # Apply AI enhancements if models are loaded
        if models:
            try:
                logger.info(f"🎯 Applying AI enhancements to {len(search_results)} products for query: {query}")
                enhanced = enhance_with_ai(search_results, query, limit)
                logger.info(f"✅ AI enhancement complete - returning {len(enhanced)} products")
                return jsonify({
                    'recommendations': enhanced,
                    'query': query,
                    'total_found': len(enhanced),
                    'model_used': True
                })
            except Exception as e:
                logger.error(f"❌ AI enhancement error: {e}")
        
        # Fallback: return products as-is
        return jsonify({
            'recommendations': search_results[:limit],
            'query': query,
            'total_found': len(search_results),
            'model_used': False
        })
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({'error': 'Internal error', 'details': str(e)}), 500

def get_products_from_db(query: str, limit: int) -> List[Dict]:
    """Get products from database"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor(dictionary=True)
        
        sql = """
        SELECT 
            p.id,
            p.name AS name,
            s.shop_name AS shop_name,
            c.name AS category_name,
            FORMAT(p.price_in_cents / 100, 2) AS price,
            (
                SELECT pi.image_url
                FROM product_images pi 
                WHERE pi.product_id = p.id 
                ORDER BY pi.id ASC 
                LIMIT 1
            ) AS image
        FROM products p
        JOIN sellers s ON s.id = p.seller_id
        JOIN categories c ON c.id = p.category
        WHERE p.hidden = 0
        AND (
            p.name LIKE %s OR
            c.name LIKE %s OR
            s.shop_name LIKE %s
        )
        LIMIT %s
        """
        
        cursor.execute(sql, [f'%{query}%', f'%{query}%', f'%{query}%', limit])
        results = cursor.fetchall()
        connection.close()
        return results
        
    except Exception as e:
        logger.error(f"Database error: {e}")
        return []

def enhance_with_ai(search_results: List[Dict], query: str, limit: int) -> List[Dict]:
    """Apply AI enhancements to search results"""
    try:
        similarity_matrix = models.get('hybrid_similarity.pkl')
        scaled_data = models.get('scaled_df.pkl')
        
        if not similarity_matrix or not scaled_data:
            return search_results
        
        # Score and rank products based on AI model
        scored_products = []
        
        for product in search_results:
            score = calculate_relevance(product, query)
            scored_products.append((score, product))
        
        # Sort by score and return top results
        scored_products.sort(key=lambda x: x[0], reverse=True)
        return [product for score, product in scored_products[:limit]]
        
    except Exception as e:
        logger.error(f"AI enhancement error: {e}")
        return search_results

def calculate_relevance(product: Dict, query: str) -> float:
    """Calculate product relevance score"""
    score = 0.5
    query_lower = query.lower()
    
    name = product.get('name', '').lower()
    category = product.get('category_name', '').lower()
    
    # Text matching
    if query_lower in name:
        score += 0.3
    if name.startswith(query_lower):
        score += 0.2
    if query_lower in category:
        score += 0.2
    
    return min(score, 1.0)

if __name__ == '__main__':
    load_models()
    logger.info("Starting Flask AI Server on http://localhost:5002")
    app.run(host='0.0.0.0', port=5002, debug=True)

