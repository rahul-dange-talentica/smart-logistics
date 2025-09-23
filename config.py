"""
Configuration settings for Smart Logistics Analytics Platform
"""

import os
from typing import Dict, Any

# Application Configuration
APP_CONFIG = {
    'title': 'Smart Logistics Analytics Platform',
    'icon': '🚚',
    'layout': 'wide',
    'sidebar_state': 'expanded'
}

# Data Configuration
DATA_CONFIG = {
    'sample_data_path': 'sample-dataset/',
    'required_files': [
        'orders.csv',
        'fleet_logs.csv', 
        'warehouse_logs.csv',
        'feedback.csv',
        'external_factors.csv',
        'clients.csv',
        'drivers.csv',
        'warehouses.csv'
    ],
    'datetime_columns': {
        'orders': ['order_date', 'promised_delivery_date', 'actual_delivery_date', 'created_at'],
        'fleet_logs': ['departure_time', 'arrival_time', 'created_at'],
        'warehouse_logs': ['picking_start', 'picking_end', 'dispatch_time'],
        'feedback': ['created_at'],
        'external_factors': ['recorded_at']
    }
}

# Analysis Configuration
ANALYSIS_CONFIG = {
    'failure_rate_thresholds': {
        'excellent': 5.0,
        'good': 8.0,
        'warning': 15.0
    },
    'on_time_rate_thresholds': {
        'excellent': 90.0,
        'good': 80.0,
        'warning': 60.0
    },
    'picking_time_threshold': 30.0,  # minutes
    'top_n_results': 10
}

# Visualization Configuration
VIZ_CONFIG = {
    'color_schemes': {
        'failure_rate': ['green', 'orange', 'red'],
        'sentiment': {
            'Positive': 'green',
            'Negative': 'red', 
            'Neutral': 'gray'
        }
    },
    'chart_height': 400,
    'chart_width': None  # Auto-width
}

# AI Configuration
AI_CONFIG = {
    'openai_model': 'gpt-3.5-turbo',
    'max_tokens': 1000,
    'temperature': 0.7,
    'enable_ai_insights': True,  # Set to False to disable AI features
    'fallback_insights': True   # Use rule-based insights if AI unavailable
}

# UI Configuration
UI_CONFIG = {
    'custom_css': """
    <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 2rem;
        }
        .metric-card {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            padding: 1rem;
            border-radius: 10px;
            color: white;
            text-align: center;
            margin: 0.5rem 0;
        }
        .insight-box {
            background: #f8f9fa;
            border-left: 5px solid #007bff;
            padding: 1rem;
            margin: 1rem 0;
            border-radius: 5px;
        }
        .recommendation-box {
            background: #e8f5e8;
            border-left: 5px solid #28a745;
            padding: 1rem;
            margin: 1rem 0;
            border-radius: 5px;
        }
        .warning-box {
            background: #fff3cd;
            border-left: 5px solid #ffc107;
            padding: 1rem;
            margin: 1rem 0;
            border-radius: 5px;
        }
    </style>
    """,
    'pages': [
        "🏠 Executive Dashboard",
        "📈 Delivery Performance", 
        "🔍 Root Cause Analysis",
        "🚛 Fleet & Warehouse",
        "💬 Customer Insights",
        "🤖 AI Recommendations"
    ]
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    'cache_ttl': 3600,  # 1 hour in seconds
    'max_rows_display': 1000,
    'chunk_size': 10000
}

def get_config(section: str) -> Dict[str, Any]:
    """Get configuration for a specific section"""
    config_map = {
        'app': APP_CONFIG,
        'data': DATA_CONFIG,
        'analysis': ANALYSIS_CONFIG,
        'viz': VIZ_CONFIG,
        'ai': AI_CONFIG,
        'ui': UI_CONFIG,
        'performance': PERFORMANCE_CONFIG
    }
    
    return config_map.get(section, {})

def get_data_path(filename: str) -> str:
    """Get full path for a data file"""
    return os.path.join(DATA_CONFIG['sample_data_path'], filename)

def is_ai_enabled() -> bool:
    """Check if AI features are enabled"""
    return AI_CONFIG.get('enable_ai_insights', False)

# Environment-specific overrides
if os.getenv('ENVIRONMENT') == 'production':
    # Production-specific settings
    PERFORMANCE_CONFIG['cache_ttl'] = 7200  # 2 hours
    AI_CONFIG['enable_ai_insights'] = True
elif os.getenv('ENVIRONMENT') == 'development':
    # Development-specific settings
    PERFORMANCE_CONFIG['cache_ttl'] = 60  # 1 minute
    AI_CONFIG['enable_ai_insights'] = False
