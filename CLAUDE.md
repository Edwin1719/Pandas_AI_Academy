# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

PandasAI Academy is an educational Streamlit application that combines conversational AI with interactive data analysis learning. The application uses a modular architecture with 6 specialized components for different aspects of data science education.

## Common Development Commands

### Running the Application
```bash
streamlit run PandasAI_Academy.py
```

### Environment Setup
```bash
# Create virtual environment
conda create -n pandasai python=3.11
conda activate pandasai

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
echo "OPENAI_API_KEY=your_key_here" > .env
```

### Dependency Management
```bash
# Install core dependencies
pip install streamlit==1.27.2 pandasai==1.5.11 pandas openai python-dotenv

# Install optional ML dependencies
pip install pycaret>=3.2.0 scikit-learn>=1.3.0

# Install visualization dependencies  
pip install plotly seaborn matplotlib pygwalker streamlit-aggrid
```

## Architecture Overview

### Modular Structure
The application follows a clean separation of concerns:

- **Main Coordinator**: `PandasAI_Academy.py` - Orchestrates all components and manages tab navigation
- **Components**: `components/` - 6 specialized educational modules
- **Configuration**: `config/settings.py` - Global settings, styling, messages, and limits
- **Utilities**: `utils/helpers.py` - Shared helper functions and session state management

### Component Modules

1. **Chat AI** (`components/chat_ai.py`)
   - Conversational data analysis using PandasAI + OpenAI
   - Manages SmartDataFrame instances and chat history
   - Generates automatic visualizations from natural language queries

2. **Pandas Tutor** (`components/pandas_tutor.py`)
   - Interactive pandas learning with multiple solution approaches
   - Keyword-based tutorial system for common operations
   - Generates practical code examples using user's actual data

3. **Guided Explorer** (`components/guided_explorer.py`)
   - 9-step comprehensive EDA workflow
   - Interactive quiz system with automatic scoring
   - Statistical analysis using SciPy for advanced insights

4. **Data Cleaner** (`components/data_cleaner.py`)
   - Advanced preprocessing with 5+ missing value strategies
   - Outlier detection and treatment using IQR and Z-score methods
   - Pipeline export/import functionality for reproducible workflows

5. **Drag Drop Visualizer** (`components/drag_drop_visualizer.py`)
   - Smart data type detection and visualization
   - Handles both PandasAI SmartDataFrame and regular pandas DataFrame
   - Fallback mechanisms for library compatibility issues

6. **ML Educator** (`components/ml_educator.py`)
   - Educational machine learning with PyCaret integration
   - Model comparison and automated feature engineering
   - Integration with cleaned data from Data Cleaner module

### Key Dependencies

**Core Stack:**
- Streamlit 1.27.2 (web framework)
- PandasAI 1.5.11 (conversational data analysis)
- Pandas 1.5.3-2.1.0 (data manipulation)
- OpenAI API (language model integration)

**Optional Dependencies:**
- PyCaret >=3.2.0 (AutoML - required for ML Educator)
- PyGWalker (drag-drop visualizations)
- SciKit-Learn >=1.3.0 (preprocessing and ML algorithms)

## Development Patterns

### Session State Management
All modules use consistent session state initialization:
```python
def initialize_session_state(self):
    if 'module_state' not in st.session_state:
        st.session_state.module_state = default_value
```

### Data Type Detection
Common pattern across modules:
```python
self.numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
self.categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
self.datetime_cols = df.select_dtypes(include=['datetime']).columns.tolist()
```

### Error Handling
- Graceful degradation when optional libraries are missing
- Try-catch blocks around external API calls
- Fallback mechanisms for visualization libraries
- Clear error messages with solution guidance

### Performance Optimization
- Use `@st.cache_resource` for expensive operations
- Session state for maintaining computations across reruns
- Lazy loading of heavy libraries within component functions

## Configuration System

### Settings (`config/settings.py`)
- `PAGE_CONFIG`: Streamlit page configuration
- `TAB_CONFIG`: List of tab names and order
- `MESSAGES`: Localized user messages
- `LIMITS`: Application constraints (file size, ML rows, etc.)
- `CACHE_CONFIG`: TTL settings for different cache types

### Environment Variables
Required: `OPENAI_API_KEY` for conversational AI features

### Styling
Custom CSS defined in `CUSTOM_CSS` within `config/settings.py` for consistent UI theming.

## Data Flow

1. **Data Loading**: CSV/Excel files uploaded via Streamlit file uploader
2. **Data Distribution**: Original DataFrame passed to all components
3. **Data Transformation**: Data Cleaner can modify data for downstream use
4. **Cross-Module Communication**: Session state used for sharing processed data
5. **Visualization**: Each component generates independent visualizations

## Adding New Components

1. Create new file in `components/` directory following the established pattern:
```python
class NewComponent:
    def __init__(self, df):
        self.df = df
        self.initialize_session_state()
    
    def initialize_session_state(self):
        # Initialize module-specific state
        pass
    
    def render(self):
        # Main component logic
        pass

def render_new_component_tab(df):
    if df is None or df.empty:
        st.error("❌ No hay datos cargados")
        return
    
    component = NewComponent(df)
    component.render()
```

2. Add import to `PandasAI_Academy.py`
3. Add tab name to `TAB_CONFIG` in `config/settings.py`
4. Add render function call to main application logic

## Error Recovery

### Common Issues:
- **Missing API Key**: Check `.env` file exists with `OPENAI_API_KEY`
- **PyCaret Import Error**: Install with `pip install pycaret>=3.2.0`
- **PyGWalker Issues**: Fallback to basic Streamlit visualizations
- **Memory Issues**: Reduce dataset size or clear cache via sidebar

### Debugging:
- Check Streamlit console for detailed error messages
- Use `st.error()` and `st.warning()` for user-friendly error display
- Session state can be inspected via `st.write(st.session_state)`

## Performance Considerations

- Application designed for datasets under 10,000 rows for optimal ML performance
- Cache TTL configured in `CACHE_CONFIG` (5min data, 30min models, 1min stats)
- Heavy libraries (PyCaret, PyGWalker) are imported only when needed
- File upload limited to 200MB by default (configurable in `LIMITS`)

## Extension Points

- **New ML Algorithms**: Extend ML Educator with additional PyCaret experiments
- **Additional Visualizations**: Add new chart types to Visualizer component
- **Data Sources**: Extend data loading to support databases or APIs
- **Export Formats**: Add new export options for analysis results
- **Educational Content**: Expand Pandas Tutor with more advanced operations