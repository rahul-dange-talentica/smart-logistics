# 🚚 Smart Logistics AI Assistant

> **An intelligent logistics analytics platform powered by AI that provides deep insights into delivery operations, failure analysis, and performance optimization.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28.0-red)](https://streamlit.io)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5--turbo-green)](https://openai.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌟 Overview

Smart Logistics AI Assistant is a comprehensive analytics platform that transforms raw logistics data into actionable insights. Using advanced AI capabilities and natural language processing, it enables logistics managers to:

- 🔍 **Query in Natural Language**: Ask questions like "Why were deliveries delayed in Mumbai yesterday?"
- 📊 **Deep Analytics**: Get comprehensive insights across orders, fleet, warehouses, and customer feedback
- 🤖 **AI-Powered Analysis**: Leverage OpenAI GPT models for intelligent data interpretation
- 📈 **Performance Comparison**: Compare cities, clients, warehouses, and time periods
- 🎯 **Root Cause Analysis**: Identify failure patterns and operational bottlenecks
- 🚀 **Predictive Insights**: Get recommendations for operational improvements

## 🏗️ Architecture

### System Block Diagram

```
                      ┌─────────────────────────────────────┐
                      │        🤖 USER INTERFACE            │
                      │       (Streamlit Chat)              │
                      │   • Natural language input         │
                      │   • Interactive visualizations     │
                      └─────────────────┬───────────────────┘
                                        │ "Why were deliveries delayed in Mumbai yesterday?"
                                        ▼
                      ┌─────────────────────────────────────┐
                      │         🧠 AI ENGINE                │
                      │       (OpenAI GPT-3.5)              │
                      │   • Entity extraction              │
                      │   • Intent understanding           │
                      │   • Response generation            │
                      └─────────────────┬───────────────────┘
                                        │ Structured entities: {cities: ["Mumbai"], time: "yesterday"}
                                        ▼
                      ┌─────────────────────────────────────┐
                      │       📊 ANALYTICS ENGINE           │
                      │    (Python/Pandas Processing)      │
                      │   • Multi-dataset filtering        │
                      │   • Cross-correlation analysis     │
                      │   • Pattern recognition            │
                      └─────────────────┬───────────────────┘
                                        │ Filtered data & insights
                                        ▼
    ┌─────────────────────────────────────────────────────────────────────────┐
    │                          💾 DATA SOURCES                                │
    │                                                                         │
    │ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
    │ │ Orders   │ │ Fleet    │ │Warehouse │ │Feedback  │ │External  │      │
    │ │ 10,000+  │ │ 10,000+  │ │ 10,000+  │ │ 10,000+  │ │ 10,000+  │      │
    │ └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
    │                                                                         │
    │ ┌──────────┐ ┌──────────┐ ┌──────────┐                                 │
    │ │ Clients  │ │ Drivers  │ │Warehouse │                                 │
    │ │   750+   │ │ 2,000+   │ │   50+    │                                 │
    │ └──────────┘ └──────────┘ └──────────┘                                 │
    └─────────────────────────────────────────────────────────────────────────┘
```

### What Each Component Does

#### 🧠 **LLM (Large Language Model) Responsibilities:**

**1. Entity Extraction:**
- Identifies **cities** (Mumbai, Delhi, Bangalore)
- Extracts **client names** (Saini LLC, Luthra PLC)
- Recognizes **time periods** (yesterday, last week, June)
- Detects **warehouses** (Warehouse 25, Warehouse 30)
- Spots **external factors** (rain, heavy traffic, festivals)

**Example:** 
```
Query: "Why did Saini LLC's orders fail in Mumbai last week?"
LLM Output: {
  "clients": ["Saini LLC"],
  "cities": ["Mumbai"], 
  "time_filter": {"type": "relative", "value": "last_week"},
  "analysis_focus": "failures"
}
```

**2. Intent Understanding:**
- Distinguishes between **comparison queries** vs **single analysis**
- Identifies **root cause investigations** vs **performance reviews**
- Recognizes **predictive questions** vs **historical analysis**

**3. Response Generation:**
- Creates **human-readable explanations** from technical data
- Provides **actionable recommendations** based on findings
- Formats responses with **clear structure and metrics**

#### 📊 **Application (Analytics Engine) Responsibilities:**

**1. Data Filtering & Processing:**
```python
# Application filters data based on LLM entities
filtered_orders = orders[
    (orders['city'] == 'Mumbai') & 
    (orders['created_at'] >= last_week_start) &
    (orders['client_id'].isin(saini_llc_ids))
]
```

**2. Cross-Dataset Analysis:**
- **Joins** orders with fleet logs to find GPS delays
- **Correlates** external factors with delivery failures
- **Links** customer feedback with order performance
- **Connects** warehouse operations with delivery times

**3. Pattern Recognition:**
- Calculates **failure rates** by city, client, time period
- Identifies **top failure reasons** and their frequency
- Detects **seasonal patterns** and external factor impacts
- Measures **performance trends** over time

**4. Metric Calculation:**
```python
# Application computes real metrics
failure_rate = (failed_orders / total_orders) * 100
delay_rate = (delayed_deliveries / total_deliveries) * 100
avg_rating = feedback_data['rating'].mean()
```

### Component Overview

```
Smart Logistics AI Assistant
├── AI Chat Interface (Streamlit)
├── LLM Entity Extraction (OpenAI GPT-3.5)
├── Multi-Dataset Analytics Engine
│   ├── Orders Analysis
│   ├── Fleet Performance
│   ├── Warehouse Operations
│   ├── Customer Feedback
│   ├── External Factors
│   └── Driver Performance
├── Intelligent Query Processing
└── Real-time Data Insights
```

## 📊 Data Sources

The platform analyzes 8 interconnected datasets:

| Dataset | Description | Key Metrics |
|---------|-------------|-------------|
| **Orders** | Order lifecycle and delivery status | Success rate, failure reasons, delivery times |
| **Fleet Logs** | Vehicle tracking and GPS data | Route efficiency, delays, breakdown incidents |
| **Warehouse Logs** | Warehouse operations and processing | Picking times, dispatch efficiency, inventory |
| **Customer Feedback** | Customer ratings and sentiment | Satisfaction scores, complaint analysis |
| **External Factors** | Weather, traffic, events | Impact on delivery performance |
| **Clients** | Customer company information | Client-specific performance metrics |
| **Drivers** | Driver and partner company data | Performance by delivery partners |
| **Warehouses** | Warehouse capacity and management | Facility-specific operations |

## ✨ Key Features

### 🤖 Intelligent Query Processing
- **Natural Language Understanding**: Process complex queries like "Compare delivery failures between Mumbai and Delhi in June"
- **Entity Extraction**: Automatically identify cities, clients, time periods, and external factors
- **Context-Aware Analysis**: Understand comparison queries, temporal analysis, and root cause investigations

### 📈 Advanced Analytics
- **Multi-Dimensional Analysis**: Cross-reference data across all 8 datasets
- **Failure Root Cause Analysis**: Identify patterns in delivery failures
- **Performance Benchmarking**: Compare performance across different dimensions
- **Seasonal Pattern Recognition**: Detect festival and weather-related trends

### 🎯 Specialized Query Types
- **Delay Analysis**: "Why were deliveries delayed in Mumbai yesterday?"
- **Failure Investigation**: "What caused Client X's order failures last week?"
- **Performance Comparison**: "Compare Delhi vs Bangalore delivery rates"
- **Warehouse Analysis**: "How is Warehouse 25 performing compared to Warehouse 30?"
- **Seasonal Planning**: "How should we prepare for festival season?"
- **Predictive Planning**: "What happens if we add 20,000 monthly orders?"

### 🌐 Smart Filtering System
- **Geographic Filtering**: City and state-based analysis
- **Temporal Filtering**: Specific dates, weeks, months, or relative timeframes
- **Client-Specific Analysis**: Performance metrics for individual clients
- **External Factor Correlation**: Impact of weather, traffic, and events
- **Warehouse-Specific Insights**: Facility-level performance analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Git (for cloning the repository)
- Internet connection (for AI features)

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-repo/smart-logistics.git
   cd smart-logistics
   ```

2. **Automated Setup** (Recommended)
   ```bash
   python setup.py
   ```
   This will:
   - Create a virtual environment
   - Install all dependencies
   - Verify data files
   - Set up configuration

3. **Manual Setup** (Alternative)
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # Windows:
   venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

4. **Configure AI Features** (Optional)
   ```bash
   # Copy sample configuration
   cp config.sample .env
   
   # Edit .env file and add your OpenAI API key
   echo "OPENAI_API_KEY=your_api_key_here" >> .env
   echo "ENABLE_AI_INSIGHTS=True" >> .env
   ```

5. **Launch the Application**
   ```bash
   # Using the runner script
   python run.py
   
   # Or directly with Streamlit
   streamlit run app.py
   ```

6. **Access the Application**
   - Open your browser to `http://localhost:8501`
   - Start asking questions about your logistics operations!

## 🎮 Usage Examples

### Basic Queries
```
"Show me overall delivery performance"
"What are the top failure reasons?"
"How many orders were processed last month?"
```

### Location-Based Analysis
```
"Why were deliveries delayed in Mumbai yesterday?"
"Compare failure rates between Delhi and Bangalore"
"Which cities have the highest delay rates?"
```

### Client-Specific Insights
```
"How is Saini LLC performing?"
"Why did Luthra PLC's orders fail last week?"
"Compare Saini LLC vs Mann Group performance"
```

### Temporal Analysis
```
"Show me June performance vs July"
"What happened in the first week of September?"
"Compare this month vs last month"
```

### External Factor Analysis
```
"How does rain affect deliveries?"
"What's the impact of heavy traffic?"
"How should we prepare for festival season?"
```

### Warehouse & Fleet Analysis
```
"How is Warehouse 25 performing?"
"Which routes have the most delays?"
"Compare Warehouse 1 vs Warehouse 5"
```

### Predictive Planning
```
"What if we add 20,000 monthly orders?"
"How should we prepare for peak season?"
"What bottlenecks should we expect?"
```

## 🛠️ Configuration

### Environment Variables (.env file)
```bash
# Application Environment
ENVIRONMENT=development  # development, production
DEBUG=True

# AI Configuration
OPENAI_API_KEY=your_openai_api_key_here
ENABLE_AI_INSIGHTS=True

# Performance Settings
CACHE_TTL=3600
MAX_ROWS_DISPLAY=1000

# UI Settings
THEME=light
```

### AI Modes

#### 🤖 Full AI Mode (Recommended)
- **Requirements**: OpenAI API key
- **Features**: Complete natural language processing, intelligent entity extraction, contextual analysis
- **Setup**: Set `ENABLE_AI_INSIGHTS=True` and provide `OPENAI_API_KEY`

#### 📊 Simple Mode
- **Requirements**: None
- **Features**: Basic data aggregation and statistics
- **Setup**: Set `ENABLE_AI_INSIGHTS=False` or omit API key

## 📁 Project Structure

```
smart-logistics/
├── app.py                 # Main Streamlit application
├── config.py             # Configuration settings
├── run.py                # Application launcher
├── setup.py              # Automated setup script
├── requirements.txt      # Python dependencies
├── .env                  # Environment configuration
├── sample-dataset/       # Sample data files
│   ├── orders.csv        # Order data
│   ├── fleet_logs.csv    # Fleet tracking data
│   ├── warehouse_logs.csv # Warehouse operations
│   ├── feedback.csv      # Customer feedback
│   ├── external_factors.csv # External conditions
│   ├── clients.csv       # Client information
│   ├── drivers.csv       # Driver data
│   └── warehouses.csv    # Warehouse details
└── venv/                 # Virtual environment
```

## 🔧 Technical Details

### Core Technologies
- **Streamlit**: Web application framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualizations
- **OpenAI GPT-3.5**: Natural language processing
- **Python-dotenv**: Environment management

### AI Pipeline
1. **Query Processing**: Natural language input parsing
2. **Entity Extraction**: LLM-powered entity and intent recognition
3. **Data Filtering**: Multi-dimensional data filtering based on extracted entities
4. **Analytics Engine**: Cross-dataset analysis and metric calculation
5. **Insight Generation**: AI-powered response formulation
6. **Response Formatting**: Structured output with visualizations

### Data Processing Features
- **Intelligent Filtering**: Geographic, temporal, and categorical filtering
- **Cross-Dataset Joins**: Seamless integration across 8 data sources
- **Real-time Analysis**: Dynamic query processing and response generation
- **Performance Optimization**: Efficient data handling and caching

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. **Fork the Repository**
2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Make Your Changes**
4. **Add Tests** (if applicable)
5. **Commit Your Changes**
   ```bash
   git commit -m 'Add amazing feature'
   ```
6. **Push to Your Branch**
   ```bash
   git push origin feature/amazing-feature
   ```
7. **Open a Pull Request**

### Development Setup
```bash
# Clone and setup development environment
git clone https://github.com/your-repo/smart-logistics.git
cd smart-logistics
python setup.py

# Install development dependencies
pip install -r requirements-dev.txt  # If available
```

## 🐛 Troubleshooting

### Common Issues

**Q: Application won't start**
```bash
# Check virtual environment
python run.py

# Verify all dependencies
pip list
```

**Q: No AI responses / Simple mode only**
- Ensure `OPENAI_API_KEY` is set in `.env`
- Check `ENABLE_AI_INSIGHTS=True` in configuration
- Verify API key validity

**Q: Data not loading**
- Ensure all CSV files exist in `sample-dataset/`
- Check file permissions
- Verify file formats match expected schema

**Q: Slow performance**
- Reduce `MAX_ROWS_DISPLAY` in configuration
- Increase `CACHE_TTL` for better caching
- Use more specific queries to reduce data processing

### Performance Optimization
- Use virtual environment for better dependency management
- Enable caching for repeated queries
- Optimize data file sizes for faster loading
- Use specific entity filters to reduce processing time

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Streamlit** for the excellent web framework
- **OpenAI** for GPT-3.5 language model
- **Plotly** for interactive visualizations
- **Pandas** for powerful data manipulation

## 📞 Support

For support, please:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review [existing issues](https://github.com/your-repo/smart-logistics/issues)
3. Create a [new issue](https://github.com/your-repo/smart-logistics/issues/new) with detailed information

---

**Made with ❤️ for the logistics industry**

*Transform your logistics data into actionable insights with AI-powered analytics.*
