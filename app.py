import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import os
from typing import Dict, List, Any
import warnings
import re
from collections import defaultdict
import openai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

warnings.filterwarnings('ignore')

# Configure page
st.set_page_config(
    page_title="Smart Logistics Analytics",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for chatbot styling
st.markdown("""
<style>
    /* Main theme variables */
    :root {
        --primary-color: #1f77b4;
        --secondary-color: #4caf50;
        --accent-color: #ff9800;
        --user-bg-light: #e3f2fd;
        --user-bg-dark: #1a237e;
        --bot-bg-light: #f1f8e9;
        --bot-bg-dark: #1b5e20;
        --insight-bg-light: #f8f9fa;
        --insight-bg-dark: #263238;
        --text-light: #000000;
        --text-dark: #ffffff;
        --border-light: #e0e0e0;
        --border-dark: #424242;
    }

    /* Main header styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: var(--primary-color);
        margin-bottom: 2rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }

    /* Chat message container */
    .chat-message {
        padding: 1.2rem;
        border-radius: 15px;
        margin: 1rem 0;
        max-width: 85%;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        position: relative;
        word-wrap: break-word;
    }

    .chat-message:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }

    /* User message styling */
    .user-message {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
        margin-left: auto;
        border-left: 4px solid #2196f3;
        color: #0d47a1;
    }

    /* Bot message styling */
    .bot-message {
        background: linear-gradient(135deg, #f1f8e9 0%, #dcedc8 100%);
        margin-right: auto;
        border-left: 4px solid #4caf50;
        color: #2e7d32;
    }

    /* Dark mode adaptations */
    [data-theme="dark"] .user-message {
        background: linear-gradient(135deg, #1a237e 0%, #283593 100%);
        color: #e3f2fd;
        border-left-color: #64b5f6;
    }
    
    [data-theme="dark"] .bot-message {
        background: linear-gradient(135deg, #1b5e20 0%, #388e3c 100%);
        color: #e8f5e8;
        border-left-color: #81c784;
    }
</style>
""", unsafe_allow_html=True)

# Add theme detection
st.markdown("""
<script>
// Detect system theme preference
function detectTheme() {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        document.documentElement.setAttribute('data-theme', 'dark');
    } else {
        document.documentElement.setAttribute('data-theme', 'light');
    }
}

// Listen for theme changes
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', detectTheme);

// Initialize theme
detectTheme();
</script>
""", unsafe_allow_html=True)

def load_logistics_data():
    """Load all datasets without caching to avoid recursion"""
    print("🔄 Starting data loading...")
    try:
        print("📊 Loading CSV files...")
        data = {
            'orders': pd.read_csv('sample-dataset/orders.csv'),
            'fleet_logs': pd.read_csv('sample-dataset/fleet_logs.csv'),
            'warehouse_logs': pd.read_csv('sample-dataset/warehouse_logs.csv'),
            'feedback': pd.read_csv('sample-dataset/feedback.csv'),
            'external_factors': pd.read_csv('sample-dataset/external_factors.csv'),
            'clients': pd.read_csv('sample-dataset/clients.csv'),
            'drivers': pd.read_csv('sample-dataset/drivers.csv'),
            'warehouses': pd.read_csv('sample-dataset/warehouses.csv')
        }
        print(f"✅ Loaded {len(data)} datasets successfully")
        
        # Convert datetime columns
        print("🕐 Converting datetime columns...")
        datetime_cols = {
            'orders': ['order_date', 'promised_delivery_date', 'actual_delivery_date', 'created_at'],
            'fleet_logs': ['departure_time', 'arrival_time', 'created_at'],
            'warehouse_logs': ['picking_start', 'picking_end', 'dispatch_time'],
            'feedback': ['created_at'],
            'external_factors': ['recorded_at']
        }
        
        for table, cols in datetime_cols.items():
            for col in cols:
                if col in data[table].columns:
                    data[table][col] = pd.to_datetime(data[table][col], errors='coerce')
        
        print("✅ Data loading completed successfully")
        return data
    except Exception as e:
        print(f"❌ Error loading data: {str(e)}")
        return {}

class LogisticsChatbot:
    def __init__(self):
        self.data = {}
        self.use_llm = self._setup_llm()
    
    def _setup_llm(self):
        """Setup LLM for intelligent query processing"""
        try:
            # Check if AI insights are enabled
            enable_ai = os.getenv('ENABLE_AI_INSIGHTS', 'False').lower() in ['true', '1', 'yes', 'on']
            
            if not enable_ai:
                print("⚠️ ENABLE_AI_INSIGHTS is disabled - using simple analysis")
                return False
            
            # Try to get OpenAI API key from environment or config
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                openai.api_key = api_key
                print("✅ AI Insights enabled with OpenAI API key - using full LLM analysis")
                return True
            else:
                print("⚠️ ENABLE_AI_INSIGHTS is enabled but no OPENAI_API_KEY found - using simple analysis")
                return False
        except Exception as e:
            print(f"⚠️ LLM setup failed: {e} - using simple analysis")
            return False
    
    def load_data(self):
        """Load data with session state caching"""
        print("🔄 LogisticsChatbot.load_data() called")
        
        # Use session state for caching
        if 'logistics_data' not in st.session_state:
            print("📊 Data not in session state, loading from files...")
            st.session_state.logistics_data = load_logistics_data()
        else:
            print("✅ Using session state cached data")
        
        self.data = st.session_state.logistics_data
        return self.data
    
    def _llm_extract_entities(self, query: str) -> Dict[str, Any]:
        """Use LLM to extract entities and understand query intent"""
        try:
            # Get available data context for entity extraction
            available_cities = sorted(self.data['orders']['city'].unique()[:15])
            available_clients = self.data['clients']['client_name'].unique()[:15]
            available_warehouses = self.data['warehouses']['warehouse_name'].unique()[:10]
            
            # Get available external factors
            available_traffic = sorted(self.data['external_factors']['traffic_condition'].unique()) if not self.data['external_factors'].empty else []
            available_weather = sorted(self.data['external_factors']['weather_condition'].unique()) if not self.data['external_factors'].empty else []
            available_events = sorted(self.data['external_factors']['event_type'].dropna().unique()) if not self.data['external_factors'].empty else []
            
            prompt = f"""
            Analyze this logistics query and extract relevant entities and filters in JSON format.

            QUERY: "{query}"

            AVAILABLE DATA:
            Cities: {', '.join(available_cities)}
            Clients: {', '.join(available_clients)}
            Warehouses: {', '.join(available_warehouses)}
            Traffic Conditions: {', '.join(available_traffic)}
            Weather Conditions: {', '.join(available_weather)}
            Event Types: {', '.join(available_events)}

            Extract and return JSON with:
            {{
                "cities": ["city1", "city2"] or [],
                "clients": ["client1"] or [], 
                "warehouses": ["warehouse1"] or [],
                "time_filter": {{
                    "type": "specific_date|specific_month|specific_week|relative|none",
                    "value": "2025-06-10|june|1st_week_sept|yesterday|last_week|etc",
                    "month_number": 6,
                    "year": 2025,
                    "day": 10,
                    "week_number": 1
                }},
                "external_factors": {{
                    "weather": ["Rain", "Fog", "Clear"] or [],
                    "traffic": ["Heavy", "Moderate", "Clear"] or [],
                    "events": ["Festival", "Holiday", "Strike"] or []
                }},
                "analysis_focus": "delays|failures|performance|comparison|prediction|general",
                "intent": "what the user wants to know"
            }}

            GUIDELINES:
            - Extract ONLY entities that are EXPLICITLY mentioned in the query
            - DO NOT extract all possible values - only extract what the user specifically asks for
            - For COMPARISON queries, extract ALL entities being compared:
              * "Compare Mumbai vs Delhi" → cities: ["Mumbai", "Delhi"], analysis_focus: "comparison"
              * "Compare Luthra PLC and Banerjee Inc" → clients: ["Luthra PLC", "Banerjee Inc"], analysis_focus: "comparison"
              * "Compare June and July in Mumbai" → cities: ["Mumbai"], analysis_focus: "comparison", intent: "compare june and july"
              * "Compare Warehouse 25 vs Warehouse 30" → warehouses: ["Warehouse 25", "Warehouse 30"], analysis_focus: "comparison"
            - For time references:
              * "june", "June" → {{"type": "specific_month", "value": "june", "month_number": 6}}
              * "2025-06-10" → {{"type": "specific_date", "value": "2025-06-10", "year": 2025, "month_number": 6, "day": 10}}
              * "1st week of Sept", "first week september" → {{"type": "specific_week", "value": "1st_week_sept", "month_number": 9, "week_number": 1}}
              * "yesterday" → {{"type": "relative", "value": "yesterday"}}
              * "last week" → {{"type": "relative", "value": "last_week"}}
            - For external factors, extract ONLY what is mentioned:
              * Weather: Only if weather is specifically mentioned (e.g., "rain delays", "fog issues")
              * Traffic: Only if traffic is specifically mentioned (e.g., "heavy traffic", "congestion")
              * Events: Only if events are specifically mentioned
              * IMPORTANT MAPPINGS for festival queries:
                - "festival period/festival season/diwali/christmas" → events: ["Festival"] ONLY
                - "holiday period/holidays" → events: ["Holiday"] ONLY
                - DO NOT include all possible values unless explicitly requested
            - Examples of CORRECT extraction:
              * "festival period delays" → events: ["Festival"], weather: [], traffic: []
              * "rain causing failures" → weather: ["Rain"], events: [], traffic: []
              * "heavy traffic issues" → traffic: ["Heavy"], weather: [], events: []
            - For analysis_focus: identify what type of analysis is being requested
            - For comparison queries involving time periods, include month names in the intent field
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=400
            )
            
            import json
            result = json.loads(response.choices[0].message.content)
            print(f"🤖 LLM entity extraction: {result}")
            return result
            
        except Exception as e:
            print(f"❌ LLM entity extraction failed: {e}")
            return {
                "cities": [], "clients": [], "warehouses": [],
                "time_filter": {"type": "none", "week_number": None}, 
                "external_factors": {"weather": [], "traffic": [], "events": []},
                "analysis_focus": "general", 
                "intent": "general analysis"
            }
    
    def _filter_data_by_entities(self, entities: Dict[str, Any]) -> pd.DataFrame:
        """Filter data based on LLM-extracted entities"""
        print("🔍 Filtering data based on LLM entities...")
        
        orders = self.data['orders'].copy()
        initial_count = len(orders)
        
        # Apply city filter
        if entities.get('cities'):
            print(f"🏙️ Filtering by cities: {entities['cities']}")
            orders = orders[orders['city'].isin(entities['cities'])]
            print(f"📊 After city filter: {len(orders)} orders")
        
        # Apply client filter
        if entities.get('clients'):
            print(f"👥 Filtering by clients: {entities['clients']}")
            clients_df = self.data['clients']
            client_ids = clients_df[clients_df['client_name'].isin(entities['clients'])]['client_id'].tolist()
            orders = orders[orders['client_id'].isin(client_ids)]
            print(f"📊 After client filter: {len(orders)} orders")
        
        # Apply warehouse filter
        if entities.get('warehouses'):
            print(f"🏭 Filtering by warehouses: {entities['warehouses']}")
            warehouse_logs = self.data['warehouse_logs']
            # Extract warehouse IDs from warehouse names
            warehouse_ids = []
            for warehouse_name in entities['warehouses']:
                # Handle "Warehouse 25" format - extract the number
                if 'warehouse' in warehouse_name.lower():
                    import re
                    match = re.search(r'warehouse\s+(\d+)', warehouse_name.lower())
                    if match:
                        warehouse_ids.append(int(match.group(1)))
                # Also check direct warehouse name matches in warehouses table
                warehouses_df = self.data['warehouses']
                matching_warehouses = warehouses_df[warehouses_df['warehouse_name'].str.contains(warehouse_name, case=False, na=False)]
                if not matching_warehouses.empty:
                    warehouse_ids.extend(matching_warehouses['warehouse_id'].tolist())
            
            if warehouse_ids:
                # Get order IDs that were processed by these warehouses
                warehouse_order_ids = warehouse_logs[warehouse_logs['warehouse_id'].isin(warehouse_ids)]['order_id'].tolist()
                orders = orders[orders['order_id'].isin(warehouse_order_ids)]
                print(f"📊 After warehouse filter (warehouses {warehouse_ids}): {len(orders)} orders")
            else:
                print(f"⚠️ No matching warehouse IDs found for {entities['warehouses']}")
        
        # Apply time filter
        time_filter = entities.get('time_filter', {})
        if time_filter.get('type') != 'none':
            print(f"🕐 Applying time filter: {time_filter}")
            
            if time_filter.get('type') == 'specific_month' and time_filter.get('month_number'):
                month_num = time_filter['month_number']
                orders = orders[orders['created_at'].dt.month == month_num]
                print(f"📅 Filtered by month {month_num}: {len(orders)} orders")
                
            elif time_filter.get('type') == 'specific_week' and time_filter.get('month_number') and time_filter.get('week_number'):
                month_num = time_filter['month_number']
                week_num = time_filter['week_number']
                
                # Filter by month first
                month_orders = orders[orders['created_at'].dt.month == month_num]
                
                if not month_orders.empty:
                    # Calculate week ranges within the month
                    year = month_orders['created_at'].dt.year.iloc[0]  # Get year from data
                    month_start = datetime(year, month_num, 1)
                    
                    # Calculate start and end dates for the specific week
                    week_start = month_start + timedelta(days=(week_num - 1) * 7)
                    week_end = week_start + timedelta(days=6)
                    
                    # Ensure we don't go beyond the month
                    if month_num == 12:
                        month_end = datetime(year + 1, 1, 1) - timedelta(days=1)
                    else:
                        month_end = datetime(year, month_num + 1, 1) - timedelta(days=1)
                    
                    week_end = min(week_end, month_end)
                    
                    # Filter orders within the week range
                    orders = month_orders[
                        (month_orders['created_at'].dt.date >= week_start.date()) &
                        (month_orders['created_at'].dt.date <= week_end.date())
                    ]
                    print(f"📅 Filtered by week {week_num} of month {month_num} ({week_start.date()} to {week_end.date()}): {len(orders)} orders")
                else:
                    orders = month_orders  # Empty dataframe
                    print(f"📅 No orders found for month {month_num}")
                
            elif time_filter.get('type') == 'specific_date':
                if time_filter.get('year') and time_filter.get('day'):
                    target_date = datetime(time_filter['year'], time_filter['month_number'], time_filter['day']).date()
                    orders = orders[orders['created_at'].dt.date == target_date]
                    print(f"📅 Filtered by date {target_date}: {len(orders)} orders")
                    
            elif time_filter.get('type') == 'relative':
                now = datetime.now()
                if time_filter.get('value') == 'yesterday':
                    target_date = (now - timedelta(days=1)).date()
                    orders = orders[orders['created_at'].dt.date == target_date]
                elif time_filter.get('value') == 'last_week':
                    week_ago = now - timedelta(days=7)
                    orders = orders[orders['created_at'] >= week_ago]
                elif time_filter.get('value') == 'last_month':
                    month_ago = now - timedelta(days=30)
                    orders = orders[orders['created_at'] >= month_ago]
                print(f"📅 Filtered by relative time: {len(orders)} orders")
                
            elif time_filter.get('type') == 'festival_period':
                # For festival period, don't apply time filter - let seasonal external factors handle it
                print(f"🎉 Festival period query detected - skipping time filter, will use seasonal analysis")
        
        # Apply external factors filter
        external_factors = entities.get('external_factors', {})
        if any(external_factors.values()):
            print(f"🌦️ Applying external factors filter: {external_factors}")
            orders = self._filter_by_external_factors(orders, external_factors)
        
        print(f"🎯 Final filtered data: {len(orders)}/{initial_count} orders")
        return orders

    def _filter_by_external_factors(self, orders: pd.DataFrame, external_factors: Dict[str, List[str]]) -> pd.DataFrame:
        """Filter orders by external factors like weather, traffic, seasonal conditions"""
        try:
            external_data = self.data['external_factors']
            if external_data.empty:
                print("⚠️ No external factors data available")
                return orders
            
            # Get order IDs that match external factor criteria
            matching_order_ids = set()
            
            # Filter by weather conditions
            weather_filters = external_factors.get('weather', [])
            if weather_filters:
                print(f"🌧️ Filtering by weather conditions: {weather_filters}")
                # Use exact weather condition values from the data
                weather_orders = external_data[external_data['weather_condition'].isin(weather_filters)]['order_id']
                matching_order_ids.update(weather_orders.tolist())
                print(f"🌦️ Found {len(weather_orders)} orders with matching weather conditions")
            
            # Filter by traffic conditions
            traffic_filters = external_factors.get('traffic', [])
            if traffic_filters:
                print(f"🚗 Filtering by traffic conditions: {traffic_filters}")
                # Use exact traffic condition values from the data
                traffic_orders = external_data[external_data['traffic_condition'].isin(traffic_filters)]['order_id']
                matching_order_ids.update(traffic_orders.tolist())
                print(f"🚦 Found {len(traffic_orders)} orders with matching traffic conditions")
            
            # Filter by event types (festivals, holidays, strikes)
            event_filters = external_factors.get('events', [])
            if event_filters:
                print(f"🎉 Filtering by events: {event_filters}")
                # Filter by specific event types including Festival
                event_orders = external_data[external_data['event_type'].isin(event_filters)]['order_id']
                matching_order_ids.update(event_orders.tolist())
                print(f"📅 Found {len(event_orders)} orders with matching event types: {event_filters}")
            
            # Apply the external factors filter
            if matching_order_ids:
                filtered_orders = orders[orders['order_id'].isin(matching_order_ids)]
                print(f"🎯 External factors filtering: {len(filtered_orders)} orders match criteria")
                return filtered_orders
            else:
                print("⚠️ No orders match the specified external factor criteria")
                return orders
                
        except Exception as e:
            print(f"❌ Error filtering by external factors: {e}")
            return orders
    
    def _generate_data_insights(self, filtered_orders: pd.DataFrame, entities: Dict[str, Any]) -> str:
        """Generate comprehensive data insights from filtered orders"""
        try:
            if filtered_orders.empty:
                return "No data found matching the specified criteria."
            
            # Check if this is a comparison query
            if entities.get('analysis_focus') == 'comparison':
                return self._generate_universal_comparison_insights(filtered_orders, entities)
            
            # Standard single-entity analysis
            return self._generate_standard_insights(filtered_orders, entities)
            
        except Exception as e:
            print(f"❌ Error generating data insights: {e}")
            return f"Error analyzing filtered data: {str(e)}"

    def _generate_universal_comparison_insights(self, filtered_orders: pd.DataFrame, entities: Dict[str, Any]) -> str:
        """Generate comparison insights for any type of entity comparison"""
        print("📊 Generating universal comparison insights...")
        
        # Determine what type of comparison this is
        cities = entities.get('cities', [])
        clients = entities.get('clients', [])
        warehouses = entities.get('warehouses', [])
        time_filter = entities.get('time_filter', {})
        query_intent = entities.get('intent', '').lower()
        
        # Detect comparison type from query intent
        if len(cities) >= 2:
            return self._compare_cities(filtered_orders, cities, entities)
        elif len(clients) >= 2:
            return self._compare_clients(filtered_orders, clients, entities)
        elif len(warehouses) >= 2:
            return self._compare_warehouses(filtered_orders, warehouses, entities)
        elif 'june' in query_intent and 'july' in query_intent:
            return self._compare_time_periods(filtered_orders, entities, ['june', 'july'])
        elif any(month in query_intent for month in ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']):
            # Extract multiple time periods from intent
            months = []
            month_map = {
                'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
                'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
            }
            for month_name, month_num in month_map.items():
                if month_name in query_intent:
                    months.append((month_name, month_num))
            if len(months) >= 2:
                return self._compare_time_periods(filtered_orders, entities, [m[0] for m in months])
        
        # Fallback to generic comparison
        return self._generate_generic_comparison(filtered_orders, entities)

    def _compare_cities(self, filtered_orders: pd.DataFrame, cities: List[str], entities: Dict[str, Any]) -> str:
        """Compare performance between cities"""
        comparison_data = {}
        time_desc = entities.get('time_filter', {}).get('value', '')
        
        for city in cities:
            city_orders = filtered_orders[filtered_orders['city'] == city]
            if not city_orders.empty:
                comparison_data[city] = self._calculate_entity_metrics(city_orders)
        
        return self._format_comparison_results("CITY", cities, comparison_data, time_desc, entities)

    def _compare_clients(self, filtered_orders: pd.DataFrame, clients: List[str], entities: Dict[str, Any]) -> str:
        """Compare performance between clients"""
        comparison_data = {}
        time_desc = entities.get('time_filter', {}).get('value', '')
        
        # Get client IDs for the client names
        clients_df = self.data['clients']
        
        for client_name in clients:
            client_rows = clients_df[clients_df['client_name'] == client_name]
            if not client_rows.empty:
                client_id = client_rows.iloc[0]['client_id']
                client_orders = filtered_orders[filtered_orders['client_id'] == client_id]
                if not client_orders.empty:
                    comparison_data[client_name] = self._calculate_entity_metrics(client_orders)
        
        return self._format_comparison_results("CLIENT", clients, comparison_data, time_desc, entities)

    def _compare_warehouses(self, filtered_orders: pd.DataFrame, warehouses: List[str], entities: Dict[str, Any]) -> str:
        """Compare performance between warehouses"""
        comparison_data = {}
        time_desc = entities.get('time_filter', {}).get('value', '')
        
        warehouse_logs = self.data['warehouse_logs']
        
        for warehouse_name in warehouses:
            # Extract warehouse ID from name (e.g., "Warehouse 25" -> 25)
            import re
            match = re.search(r'warehouse\s+(\d+)', warehouse_name.lower())
            if match:
                warehouse_id = int(match.group(1))
                warehouse_order_ids = warehouse_logs[warehouse_logs['warehouse_id'] == warehouse_id]['order_id'].tolist()
                warehouse_orders = filtered_orders[filtered_orders['order_id'].isin(warehouse_order_ids)]
                if not warehouse_orders.empty:
                    comparison_data[warehouse_name] = self._calculate_entity_metrics(warehouse_orders)
        
        return self._format_comparison_results("WAREHOUSE", warehouses, comparison_data, time_desc, entities)

    def _compare_time_periods(self, filtered_orders: pd.DataFrame, entities: Dict[str, Any], periods: List[str]) -> str:
        """Compare performance between time periods"""
        comparison_data = {}
        
        month_map = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
            'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        
        for period in periods:
            month_num = month_map.get(period.lower())
            if month_num:
                period_orders = filtered_orders[filtered_orders['created_at'].dt.month == month_num]
                if not period_orders.empty:
                    comparison_data[period.title()] = self._calculate_entity_metrics(period_orders)
        
        entity_filter = ""
        if entities.get('cities'):
            entity_filter = f" in {', '.join(entities['cities'])}"
        
        return self._format_comparison_results("TIME PERIOD", periods, comparison_data, entity_filter, entities)

    def _calculate_entity_metrics(self, orders: pd.DataFrame) -> Dict[str, Any]:
        """Calculate comprehensive metrics for any entity including all datasets"""
        total = len(orders)
        failed = len(orders[orders['status'] == 'Failed'])
        delivered = len(orders[orders['status'] == 'Delivered'])
        failure_rate = (failed / total) * 100 if total > 0 else 0
        
        # Get failure reasons
        failures = orders[orders['status'] == 'Failed']
        failure_reasons = failures['failure_reason'].value_counts().head(3).to_dict()
        
        # Calculate delays
        delivered_with_dates = orders[
            (orders['status'] == 'Delivered') & 
            orders['actual_delivery_date'].notna() & 
            orders['promised_delivery_date'].notna()
        ]
        delayed_orders = delivered_with_dates[
            delivered_with_dates['actual_delivery_date'] > delivered_with_dates['promised_delivery_date']
        ]
        delay_rate = (len(delayed_orders) / len(delivered_with_dates)) * 100 if len(delivered_with_dates) > 0 else 0
        
        # Enhanced metrics from other datasets
        order_ids = orders['order_id'].tolist()
        
        # Fleet performance metrics
        fleet_metrics = self._get_fleet_metrics_for_orders(order_ids)
        
        # Customer feedback metrics
        feedback_metrics = self._get_feedback_metrics_for_orders(order_ids)
        
        return {
            'total_orders': total,
            'failed_orders': failed,
            'delivered_orders': delivered,
            'failure_rate': failure_rate,
            'delay_rate': delay_rate,
            'failure_reasons': failure_reasons,
            'fleet_metrics': fleet_metrics,
            'feedback_metrics': feedback_metrics
        }

    def _get_fleet_metrics_for_orders(self, order_ids: List[int]) -> Dict[str, Any]:
        """Get fleet performance metrics for specific orders"""
        try:
            fleet_data = self.data['fleet_logs']
            if fleet_data.empty:
                return {}
                
            relevant_fleet = fleet_data[fleet_data['order_id'].isin(order_ids)]
            if relevant_fleet.empty:
                return {}
            
            # GPS delay analysis
            gps_delays = relevant_fleet['gps_delay_notes'].notna().sum()
            gps_delay_rate = (gps_delays / len(relevant_fleet)) * 100
            
            # Most common delay reason
            top_delay_reason = relevant_fleet['gps_delay_notes'].value_counts().index[0] if not relevant_fleet['gps_delay_notes'].value_counts().empty else "None"
            
            return {
                'gps_delay_rate': gps_delay_rate,
                'top_delay_reason': top_delay_reason,
                'total_fleet_records': len(relevant_fleet)
            }
        except Exception as e:
            print(f"❌ Error getting fleet metrics: {e}")
            return {}

    def _get_feedback_metrics_for_orders(self, order_ids: List[int]) -> Dict[str, Any]:
        """Get customer feedback metrics for specific orders"""
        try:
            feedback_data = self.data['feedback']
            if feedback_data.empty:
                return {}
                
            relevant_feedback = feedback_data[feedback_data['order_id'].isin(order_ids)]
            if relevant_feedback.empty:
                return {}
            
            # Sentiment analysis
            negative_sentiment = len(relevant_feedback[relevant_feedback['sentiment'] == 'Negative'])
            negative_rate = (negative_sentiment / len(relevant_feedback)) * 100
            avg_rating = relevant_feedback['rating'].mean()
            
            return {
                'negative_sentiment_rate': negative_rate,
                'avg_rating': avg_rating,
                'total_feedback_records': len(relevant_feedback)
            }
        except Exception as e:
            print(f"❌ Error getting feedback metrics: {e}")
            return {}

    def _format_comparison_results(self, entity_type: str, entities: List[str], comparison_data: Dict[str, Dict], context_desc: str, query_entities: Dict[str, Any]) -> str:
        """Format comparison results in a standardized way"""
        context = f"""
{entity_type} COMPARISON ANALYSIS FOR: "{query_entities.get('intent', 'Comparison')}"

COMPARISON CONTEXT: {context_desc}
{entity_type}S ANALYZED: {', '.join(entities)}

DETAILED {entity_type} BREAKDOWN:
"""
        
        for entity, data in comparison_data.items():
            # Enhanced comparison with fleet and feedback data
            fleet_info = ""
            if data.get('fleet_metrics'):
                fleet_info = f"""
- GPS Delay Rate: {data['fleet_metrics'].get('gps_delay_rate', 0):.1f}%
- Top Delay Reason: {data['fleet_metrics'].get('top_delay_reason', 'N/A')}"""
            
            feedback_info = ""
            if data.get('feedback_metrics'):
                feedback_info = f"""
- Customer Satisfaction: {data['feedback_metrics'].get('avg_rating', 0):.1f}/5
- Negative Sentiment: {data['feedback_metrics'].get('negative_sentiment_rate', 0):.1f}%"""
            
            context += f"""
{entity.upper()}:
- Total Orders: {data['total_orders']:,}
- Failed Orders: {data['failed_orders']:,} ({data['failure_rate']:.1f}% failure rate)  
- Delivered Orders: {data['delivered_orders']:,}
- Delay Rate: {data['delay_rate']:.1f}% of delivered orders{fleet_info}{feedback_info}

Top Failure Reasons in {entity}:
{chr(10).join([f"  * {reason}: {count} cases ({(count/data['failed_orders'])*100:.1f}%)" for reason, count in data['failure_reasons'].items()]) if data['failure_reasons'] else "  * No failures recorded"}
"""
        
        # Add comparative summary
        if len(comparison_data) >= 2:
            sorted_entities = sorted(comparison_data.items(), key=lambda x: x[1]['failure_rate'])
            best_entity = sorted_entities[0][0]
            worst_entity = sorted_entities[-1][0]
            
            context += f"""
COMPARATIVE SUMMARY:
- Best Performing {entity_type}: {best_entity} ({comparison_data[best_entity]['failure_rate']:.1f}% failure rate)
- Worst Performing {entity_type}: {worst_entity} ({comparison_data[worst_entity]['failure_rate']:.1f}% failure rate)
- Performance Gap: {comparison_data[worst_entity]['failure_rate'] - comparison_data[best_entity]['failure_rate']:.1f} percentage points

ANALYSIS FOCUS: {query_entities.get('analysis_focus', 'comparison')}
"""
        
        return context

    def _generate_generic_comparison(self, filtered_orders: pd.DataFrame, entities: Dict[str, Any]) -> str:
        """Generate generic comparison when specific comparison type cannot be determined"""
        return f"""
COMPARISON ANALYSIS FOR: "{entities.get('intent', 'Comparison')}"

The query appears to be asking for a comparison, but I need more specific entities to compare.

AVAILABLE DATA SUMMARY:
- Total Orders in Filter: {len(filtered_orders):,}
- Failed Orders: {len(filtered_orders[filtered_orders['status'] == 'Failed']):,}
- Success Rate: {((len(filtered_orders[filtered_orders['status'] == 'Delivered'])/len(filtered_orders))*100):.1f}%

To get a detailed comparison, please specify:
- Multiple cities (e.g., "Compare Mumbai vs Delhi")
- Multiple clients (e.g., "Compare Luthra PLC vs Banerjee Inc") 
- Multiple time periods (e.g., "Compare June vs July")
- Multiple warehouses (e.g., "Compare Warehouse 25 vs Warehouse 30")

ANALYSIS FOCUS: {entities.get('analysis_focus', 'comparison')}
"""

    def _generate_standard_insights(self, filtered_orders: pd.DataFrame, entities: Dict[str, Any]) -> str:
        """Generate standard insights for single entity analysis"""
        # Check if this is a festival period analysis
        is_festival_analysis = (entities.get('time_filter', {}).get('type') == 'festival_period' or 
                               'Festival' in entities.get('external_factors', {}).get('events', []))
        # Basic metrics
        total_orders = len(filtered_orders)
        failed_orders = len(filtered_orders[filtered_orders['status'] == 'Failed'])
        delivered_orders = len(filtered_orders[filtered_orders['status'] == 'Delivered'])
        failure_rate = (failed_orders / total_orders) * 100 if total_orders > 0 else 0
        
        # Delay analysis
        delivered_with_dates = filtered_orders[
            (filtered_orders['status'] == 'Delivered') & 
            filtered_orders['actual_delivery_date'].notna() & 
            filtered_orders['promised_delivery_date'].notna()
        ]
        delayed_orders = delivered_with_dates[
            delivered_with_dates['actual_delivery_date'] > delivered_with_dates['promised_delivery_date']
        ]
        delay_rate = (len(delayed_orders) / len(delivered_with_dates)) * 100 if len(delivered_with_dates) > 0 else 0
        
        # Failure reasons
        failure_reasons = filtered_orders[filtered_orders['status'] == 'Failed']['failure_reason'].value_counts().head(5)
        
        # City performance  
        city_stats = filtered_orders.groupby('city').agg({
            'order_id': 'count',
            'status': lambda x: (x == 'Failed').sum()
        }).rename(columns={'order_id': 'total', 'status': 'failed'})
        city_stats['failure_rate'] = (city_stats['failed'] / city_stats['total'] * 100).round(1)
        city_stats = city_stats.sort_values('total', ascending=False)
        
        # Time patterns
        date_range = f"{filtered_orders['created_at'].min().strftime('%Y-%m-%d')} to {filtered_orders['created_at'].max().strftime('%Y-%m-%d')}"
        
        # Enhanced multi-dataset analysis
        order_ids = filtered_orders['order_id'].tolist()
        
        # External factors analysis
        external_insights = ""
        if not self.data['external_factors'].empty:
            external_data = self.data['external_factors'][self.data['external_factors']['order_id'].isin(order_ids)]
            if not external_data.empty:
                weather_impact = external_data['weather_condition'].value_counts().head(3).to_dict()
                traffic_impact = external_data['traffic_condition'].value_counts().head(3).to_dict()
                external_insights = f"""
EXTERNAL FACTORS:
Weather Conditions: {weather_impact}
Traffic Conditions: {traffic_impact}"""

        # Fleet and Driver Analysis
        fleet_insights = self._analyze_fleet_performance(order_ids)
        
        # Customer Feedback Analysis  
        feedback_insights = self._analyze_customer_feedback(order_ids)
        
        # Driver Performance Analysis
        driver_insights = self._analyze_driver_performance(order_ids)
        
        # Festival-specific analysis
        festival_analysis = ""
        if is_festival_analysis:
            # For festival analysis, provide both filtered results AND comprehensive seasonal analysis
            festival_analysis = self._generate_festival_specific_insights(self.data['orders'])  # Use all orders for seasonal patterns

        context = f"""
FILTERED DATA ANALYSIS FOR QUERY: "{entities.get('intent', 'Analysis')}"

FILTER APPLIED:
{f"Cities: {entities.get('cities', [])}" if entities.get('cities') else ""}
{f"Clients: {entities.get('clients', [])}" if entities.get('clients') else ""}
{f"Time Filter: {entities.get('time_filter', {}).get('value', 'None')}" if entities.get('time_filter', {}).get('type') != 'none' else ""}
{f"Seasonal Analysis: Festival Period" if is_festival_analysis else ""}

CORE METRICS:
- Total Orders: {total_orders:,}
- Successful Deliveries: {delivered_orders:,} ({((delivered_orders/total_orders)*100):.1f}%)
- Failed Deliveries: {failed_orders:,} ({failure_rate:.1f}%)
- Delayed Deliveries: {len(delayed_orders):,} ({delay_rate:.1f}% of delivered orders)
- Date Range: {date_range}

TOP FAILURE REASONS:
{chr(10).join([f"- {reason}: {count} cases ({(count/failed_orders)*100:.1f}%)" for reason, count in failure_reasons.items()]) if not failure_reasons.empty else "- No failures in filtered data"}

CITY PERFORMANCE:
{chr(10).join([f"- {city}: {row['total']:,} orders, {row['failure_rate']:.1f}% failure rate" for city, row in city_stats.head(5).iterrows()])}
{external_insights}
{fleet_insights}
{feedback_insights}
{driver_insights}
{festival_analysis}

ANALYSIS FOCUS: {entities.get('analysis_focus', 'general')}
"""
        return context

    def _generate_festival_specific_insights(self, filtered_orders: pd.DataFrame) -> str:
        """Generate festival-specific insights and recommendations"""
        try:
            order_ids = filtered_orders['order_id'].tolist()
            
            # Seasonal patterns by month
            monthly_stats = filtered_orders.groupby(filtered_orders['created_at'].dt.month).agg({
                'order_id': 'count',
                'status': lambda x: (x == 'Failed').sum()
            }).rename(columns={'order_id': 'total', 'status': 'failed'})
            monthly_stats['failure_rate'] = (monthly_stats['failed'] / monthly_stats['total'] * 100).round(1)
            monthly_stats = monthly_stats.sort_values('total', ascending=False)
            
            month_names = {1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
                          7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'}
            
            # Peak season identification (highest volume months)
            peak_months = monthly_stats.head(3)
            
            # External factors during high-volume periods
            external_data = self.data['external_factors']
            festival_external = ""
            if not external_data.empty:
                # Get external factors for orders
                relevant_external = external_data[external_data['order_id'].isin(order_ids)]
                if not relevant_external.empty:
                    weather_patterns = relevant_external['weather_condition'].value_counts().head(3).to_dict()
                    traffic_patterns = relevant_external['traffic_condition'].value_counts().head(3).to_dict()
                    festival_external = f"""
EXTERNAL FACTORS DURING PEAK PERIODS:
Weather Patterns: {weather_patterns}
Traffic Patterns: {traffic_patterns}"""
            
            # Fleet performance during peak periods
            fleet_data = self.data['fleet_logs']
            peak_fleet_insights = ""
            if not fleet_data.empty:
                peak_fleet = fleet_data[fleet_data['order_id'].isin(order_ids)]
                if not peak_fleet.empty:
                    # Most common GPS delays during peak periods
                    peak_delays = peak_fleet['gps_delay_notes'].value_counts().head(3).to_dict()
                    delay_rate = (peak_fleet['gps_delay_notes'].notna().sum() / len(peak_fleet)) * 100
                    peak_fleet_insights = f"""
FLEET PERFORMANCE DURING PEAK PERIODS:
GPS Delay Rate: {delay_rate:.1f}%
Common Delay Reasons: {peak_delays}"""
            
            # Customer sentiment during peak periods
            feedback_data = self.data['feedback']
            customer_insights = ""
            if not feedback_data.empty:
                peak_feedback = feedback_data[feedback_data['order_id'].isin(order_ids)]
                if not peak_feedback.empty:
                    sentiment_dist = peak_feedback['sentiment'].value_counts().to_dict()
                    avg_rating = peak_feedback['rating'].mean()
                    customer_insights = f"""
CUSTOMER EXPERIENCE DURING PEAK PERIODS:
Sentiment Distribution: {sentiment_dist}
Average Rating: {avg_rating:.1f}/5"""

            festival_insights = f"""
FESTIVAL/SEASONAL PERIOD ANALYSIS:

MONTHLY VOLUME PATTERNS:
{chr(10).join([f"- {month_names.get(month, month)}: {row['total']:,} orders, {row['failure_rate']:.1f}% failure rate" for month, row in monthly_stats.head(6).iterrows()])}

PEAK SEASON IDENTIFICATION:
{chr(10).join([f"- {month_names.get(month, month)}: {row['total']:,} orders (Peak Season)" for month, row in peak_months.iterrows()])}
{festival_external}
{peak_fleet_insights}
{customer_insights}

FESTIVAL PREPARATION RECOMMENDATIONS:
- Scale up delivery capacity during {', '.join([month_names.get(month, str(month)) for month, _ in peak_months.iterrows()])}
- Address top GPS delay reasons: {list(peak_delays.keys())[:2] if 'peak_delays' in locals() else ['Address verification', 'Traffic management']}
- Implement proactive customer communication during peak periods
- Monitor and optimize fleet deployment in high-traffic areas
- Prepare contingency plans for weather-related disruptions
"""
            
            return festival_insights
            
        except Exception as e:
            print(f"❌ Error generating festival insights: {e}")
            return "\nFESTIVAL ANALYSIS: Unable to generate festival-specific insights"

    def _analyze_fleet_performance(self, order_ids: List[int]) -> str:
        """Analyze fleet performance and GPS delay insights"""
        try:
            fleet_data = self.data['fleet_logs']
            if fleet_data.empty:
                return ""
                
            # Filter fleet logs for our orders
            relevant_fleet = fleet_data[fleet_data['order_id'].isin(order_ids)]
            if relevant_fleet.empty:
                return "\nFLEET PERFORMANCE: No fleet data available for filtered orders"
            
            # Analyze GPS delay reasons
            gps_delays = relevant_fleet['gps_delay_notes'].value_counts().head(5).to_dict()
            
            # Calculate delivery time performance
            relevant_fleet = relevant_fleet.copy()
            relevant_fleet['delivery_duration'] = (
                pd.to_datetime(relevant_fleet['arrival_time']) - 
                pd.to_datetime(relevant_fleet['departure_time'])
            ).dt.total_seconds() / 3600  # hours
            
            avg_delivery_time = relevant_fleet['delivery_duration'].mean()
            
            # Route performance
            route_performance = relevant_fleet.groupby('route_code').agg({
                'order_id': 'count',
                'delivery_duration': 'mean'
            }).rename(columns={'order_id': 'total_orders', 'delivery_duration': 'avg_duration'})
            route_performance = route_performance.sort_values('total_orders', ascending=False).head(3)
            
            fleet_insights = f"""
FLEET & LOGISTICS PERFORMANCE:
Top GPS Delay Reasons: {gps_delays}
Average Delivery Time: {avg_delivery_time:.1f} hours
Top Routes by Volume:
{chr(10).join([f"  - {route}: {row['total_orders']} orders, {row['avg_duration']:.1f}h avg" for route, row in route_performance.iterrows()])}"""
            
            return fleet_insights
            
        except Exception as e:
            print(f"❌ Error analyzing fleet performance: {e}")
            return "\nFLEET PERFORMANCE: Analysis unavailable"

    def _analyze_customer_feedback(self, order_ids: List[int]) -> str:
        """Analyze customer feedback and sentiment"""
        try:
            feedback_data = self.data['feedback']
            if feedback_data.empty:
                return ""
                
            # Filter feedback for our orders
            relevant_feedback = feedback_data[feedback_data['order_id'].isin(order_ids)]
            if relevant_feedback.empty:
                return "\nCUSTOMER FEEDBACK: No feedback available for filtered orders"
            
            # Sentiment analysis
            sentiment_counts = relevant_feedback['sentiment'].value_counts().to_dict()
            avg_rating = relevant_feedback['rating'].mean()
            
            # Most common complaints
            negative_feedback = relevant_feedback[relevant_feedback['sentiment'] == 'Negative']
            common_complaints = []
            if not negative_feedback.empty:
                # Extract key phrases from feedback text
                complaint_keywords = {}
                for text in negative_feedback['feedback_text'].dropna():
                    words = text.lower().split()
                    for word in ['late', 'delayed', 'wrong', 'address', 'driver', 'package', 'update']:
                        if word in words:
                            complaint_keywords[word] = complaint_keywords.get(word, 0) + 1
                
                common_complaints = sorted(complaint_keywords.items(), key=lambda x: x[1], reverse=True)[:3]
            
            feedback_insights = f"""
CUSTOMER FEEDBACK ANALYSIS:
Sentiment Distribution: {sentiment_counts}
Average Rating: {avg_rating:.1f}/5
Common Complaint Keywords: {dict(common_complaints) if common_complaints else 'No major patterns'}
Total Feedback Records: {len(relevant_feedback)}"""
            
            return feedback_insights
            
        except Exception as e:
            print(f"❌ Error analyzing customer feedback: {e}")
            return "\nCUSTOMER FEEDBACK: Analysis unavailable"

    def _analyze_driver_performance(self, order_ids: List[int]) -> str:
        """Analyze driver performance and partner company insights"""
        try:
            fleet_data = self.data['fleet_logs']
            drivers_data = self.data['drivers']
            
            if fleet_data.empty or drivers_data.empty:
                return ""
                
            # Get relevant fleet logs
            relevant_fleet = fleet_data[fleet_data['order_id'].isin(order_ids)]
            if relevant_fleet.empty:
                return "\nDRIVER PERFORMANCE: No driver data available for filtered orders"
            
            # Get driver details
            driver_ids = relevant_fleet['driver_id'].unique()
            relevant_drivers = drivers_data[drivers_data['driver_id'].isin(driver_ids)]
            
            # Partner company performance
            fleet_with_drivers = relevant_fleet.merge(relevant_drivers[['driver_id', 'partner_company', 'status']], 
                                                     on='driver_id', how='left')
            
            partner_performance = fleet_with_drivers.groupby('partner_company').agg({
                'order_id': 'count',
                'gps_delay_notes': lambda x: x.notna().sum()  # Count of orders with delays
            }).rename(columns={'order_id': 'total_orders', 'gps_delay_notes': 'delayed_orders'})
            
            partner_performance['delay_rate'] = (partner_performance['delayed_orders'] / 
                                                partner_performance['total_orders'] * 100).round(1)
            partner_performance = partner_performance.sort_values('total_orders', ascending=False)
            
            # Driver status analysis
            driver_status_dist = relevant_drivers['status'].value_counts().to_dict()
            
            driver_insights = f"""
DRIVER & PARTNER ANALYSIS:
Partner Company Performance:
{chr(10).join([f"  - {company}: {row['total_orders']} orders, {row['delay_rate']:.1f}% delay rate" for company, row in partner_performance.head(3).iterrows()])}
Driver Status Distribution: {driver_status_dist}
Unique Drivers Involved: {len(driver_ids)}"""
            
            return driver_insights
            
        except Exception as e:
            print(f"❌ Error analyzing driver performance: {e}")
            return "\nDRIVER PERFORMANCE: Analysis unavailable"
    
    def _llm_generate_response(self, query: str, data_insights: str) -> str:
        """Use LLM to generate final response based on data insights"""
        try:
            prompt = f"""
You are a logistics data analyst AI. You have been provided with ACTUAL FILTERED DATA from a logistics database. Analyze this real data and provide comprehensive insights.

USER QUERY: "{query}"

ACTUAL DATA ANALYSIS RESULTS:
{data_insights}

Instructions:
1. Answer the user's specific question using the actual data provided
2. Identify key patterns, trends, and root causes from the real data
3. Provide actionable recommendations based on the findings
4. Use a professional, structured format with clear sections
5. Include specific metrics, percentages, and concrete insights from the data
6. Explain WHY certain patterns exist and WHAT can be done about them

Format Guidelines:
- Start with a direct answer to the user's question
- Use clear headers and bullet points for readability  
- Include relevant emojis for visual appeal
- Provide specific numbers and percentages from the actual data
- End with actionable next steps or recommendations
- Use the exact metrics provided in the data analysis

Remember: This is REAL data from the logistics system. Base your entire response on the actual figures and patterns shown in the analysis results.
"""
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=1500
            )
            
            result = response.choices[0].message.content
            print(f"🤖 LLM response generation completed. Response length: {len(result)} characters")
            return result
            
        except Exception as e:
            print(f"❌ LLM response generation failed: {e}")
            return f"I found the following insights from your query:\n\n{data_insights}\n\nNote: Advanced analysis unavailable due to LLM processing error."

    def analyze_query(self, query: str) -> str:
        """Main method to analyze user query and return response"""
        print(f"🤖 Starting full LLM analysis for query: '{query}'")
        
        try:
            if self.use_llm:
                print("🧠 Using full LLM pipeline...")
                
                # Step 1: Extract entities using LLM
                entities = self._llm_extract_entities(query)
                
                # Step 2: Filter data based on entities
                filtered_orders = self._filter_data_by_entities(entities)
                
                # Step 3: Generate data insights from filtered data
                data_insights = self._generate_data_insights(filtered_orders, entities)
                
                # Step 4: Use LLM to generate final response
                final_response = self._llm_generate_response(query, data_insights)
                
                return final_response
            else:
                # Simple fallback without LLM
                print("📊 Using simple data analysis...")
                return self._simple_analysis(query)
                
        except Exception as e:
            print(f"❌ Error in analyze_query: {str(e)}")
            return f"I encountered an error analyzing your query: {str(e)}. Please try rephrasing your question."

    def _simple_analysis(self, query: str) -> str:
        """Simple analysis without LLM"""
        orders = self.data['orders']
        total_orders = len(orders)
        failed_orders = len(orders[orders['status'] == 'Failed'])
        failure_rate = (failed_orders / total_orders) * 100
        
        return f"""📊 **Basic Logistics Overview**

**Key Metrics:**
• Total orders: {total_orders:,}
• Failed deliveries: {failed_orders:,}
• Failure rate: {failure_rate:.1f}%

💡 **Note:** Enable AI Insights with OpenAI API key for detailed analysis of your specific query: "{query}"

**To enable advanced analysis:**
1. Set ENABLE_AI_INSIGHTS=True in your .env file
2. Add your OPENAI_API_KEY to the .env file
3. Restart the application
"""

def initialize_chat_history():
    """Initialize chat history in session state"""
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": """👋 **Welcome to Smart Logistics AI Assistant!**

I can help you analyze your logistics data and answer questions like:

🔍 **Delay Analysis:**
• "Why were deliveries delayed in Mumbai yesterday?"
• "What caused delays in the past week?"

❌ **Failure Investigation:**
• "Why did Client X's orders fail in the past week?"
• "Explain the top reasons for delivery failures from Warehouse B in August?"

📊 **Performance Comparison:**
• "Compare delivery failure causes between New Delhi and Bengaluru last month?"

🔮 **Predictive Analysis:**
• "If we onboard Client Y with 20,000 extra monthly orders, what new failure risks should we expect?"

🎉 **Strategic Planning:**
• "What are the likely causes of delivery failures during the festival period, and how should we prepare?"

**Just ask me anything about your logistics operations!** 🚚"""
            }
        ]

def display_chat_message(role: str, content: str):
    """Display a chat message with proper styling"""
    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong><br>
            {content}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message bot-message">
            <strong>🤖 AI Assistant:</strong><br>
            {content}
        </div>
        """, unsafe_allow_html=True)

def main():
    st.markdown('<h1 class="main-header">🤖 Smart Logistics AI Assistant</h1>', unsafe_allow_html=True)
    st.markdown("**Ask me anything about your logistics operations - I'll analyze the data and provide insights!**")
    
    # Initialize chatbot
    chatbot = LogisticsChatbot()
    
    # Show AI status in sidebar
    with st.sidebar:
        if chatbot.use_llm:
            st.success("🤖 AI Insights: Enabled (Full LLM)")
        else:
            st.info("🔧 AI Insights: Simple mode")
    
    # Load data
    with st.spinner("🔄 Loading logistics data..."):
        data = chatbot.load_data()
    
    if not data:
        st.error("❌ Failed to load data. Please check if the sample-dataset folder exists with all CSV files.")
        return
    
    # Initialize chat history
    initialize_chat_history()
    
    # Sidebar with quick stats
    st.sidebar.title("📊 Quick Stats")
    
    try:
        orders = data['orders']
        total_orders = len(orders)
        failed_orders = len(orders[orders['status'] == 'Failed'])
        failure_rate = (failed_orders / total_orders) * 100 if total_orders > 0 else 0
        
        st.sidebar.metric("Total Orders", f"{total_orders:,}")
        st.sidebar.metric("Failed Deliveries", f"{failed_orders:,}")
        st.sidebar.metric("Failure Rate", f"{failure_rate:.1f}%")
        
        # Top cities by volume
        st.sidebar.subheader("🏙️ Top Cities")
        top_cities = orders['city'].value_counts().head(5)
        for city, count in top_cities.items():
            st.sidebar.write(f"• {city}: {count:,}")
        
        # Sample questions
        st.sidebar.subheader("💡 Try asking:")
        sample_questions = [
            "Why were deliveries delayed in Ahmedabad in July month?",
            "Why did orders fail for client Luthra PLC ?",
            "Explain the top reasons for delivery failures linked to Warehouse 25 in August?",
            "Can you compare delivery failure causes between Ahmedabad and New Delhi in July month?",
            "Can you compare delivery failure causes for warehouse 5 and 15 for May?",
            "What are the likely causes of delivery failures during the festival period, and how should we prepare?",
            "What are the likely causes of delivery failures during the festival period for New Delhi, and how should we prepare?",
            "If we onboard client Subramanian LLC with ~20,000 extra monthly orders, what new failure risks should we expect and how do we mitigate them?",
        ]
        
        # Initialize sample question tracking
        if "last_sample_question" not in st.session_state:
            st.session_state.last_sample_question = None
        if "sample_question_processed" not in st.session_state:
            st.session_state.sample_question_processed = False
        
        for i, question in enumerate(sample_questions):
            button_key = f"sample_btn_{i}"
            if st.sidebar.button(f"💬 {question}", key=button_key):
                # Check if this is a different question or first time
                if (st.session_state.last_sample_question != question or 
                    not st.session_state.sample_question_processed):
                    
                    # Update tracking
                    st.session_state.last_sample_question = question
                    st.session_state.sample_question_processed = True
                    
                    # Add user message
                    st.session_state.messages.append({"role": "user", "content": question})
                    
                    # Process the question
                    with st.spinner("🤔 Analyzing..."):
                        response = chatbot.analyze_query(question)
                    
                    # Add assistant response
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    
                    # Rerun to show the new messages
                    st.rerun()
        
        # Reset the processed flag when a new manual message is added
        # This will be handled in the main chat input section
        
    except Exception as e:
        st.sidebar.error(f"Error loading stats: {str(e)}")
    
    # Main chat interface
    st.subheader("💬 Chat with AI Assistant")
    
    # Display chat history
    for message in st.session_state.messages:
        display_chat_message(message["role"], message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask me about your logistics operations..."):
        print(f"\n🗣️ USER INPUT RECEIVED: '{prompt}'")
        print("=" * 60)
        
        # Reset sample question tracking for manual input
        st.session_state.sample_question_processed = False
        st.session_state.last_sample_question = None
        
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        display_chat_message("user", prompt)
        
        # Generate AI response
        with st.spinner("🤔 Analyzing your query..."):
            try:
                print("🤖 Starting chatbot analysis...")
                response = chatbot.analyze_query(prompt)
                print(f"✅ Analysis completed. Response length: {len(response)} characters")
                st.session_state.messages.append({"role": "assistant", "content": response})
                display_chat_message("assistant", response)
                print("✅ Response displayed to user")
                print("=" * 60)
            except Exception as e:
                error_response = f"I encountered an error: {str(e)}. Please try rephrasing your question or check if the data is available."
                st.session_state.messages.append({"role": "assistant", "content": error_response})
                display_chat_message("assistant", error_response)
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = st.session_state.messages[:1]  # Keep welcome message
        st.rerun()

if __name__ == "__main__":
    main()
