This project is a simple AI-powered web app that estimates house prices based on a natural description of a property.

Instead of filling long forms, the user can just describe the house in plain English, and the system:

extracts important features using AI
predicts the price using a machine learning model
explains the result in a simple, human-friendly way

--------------------------
project-flow:
1.User writes something like:"A house built in 2005, 1800 sqft, 2 bathrooms, good basement..."

2.The app:
uses an LLM (Gemini) to extract structured features
checks if something is missing
asks only for missing details (if needed)
3.When all data is ready:
the ML model predicts the price
another LLM explains the result in simple language

--------------------------
The project is built as a 3-step pipeline:

1. LLM Stage 1 – Feature Extraction
Input: user text
Output: structured features (LotArea, YearBuilt, etc.)
Handles messy and natural language
2. ML Model – Price Prediction
A trained Random Forest model
Uses only selected features (12 features)
Includes preprocessing inside the pipeline:
imputation
scaling
encoding
3. LLM Stage 2 – Interpretation
Takes:
predicted price
extracted features
training statistics
Returns:
simple explanation
key factors affecting price
user-friendly summary

---------------------------
ui(streamlit):
The interface is designed to be simple:

User writes a property description
If something is missing → the app asks only for those fields
Then it shows:
💰 Estimated price
🧾 Explanation
📊 Key factors

-----------------------------

Project structure:
real-estate-agent/
│
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── schemas.py          # Request/response models
│   ├── model_loader.py     # Loads trained pipeline
│   ├── predictor.py        # Runs prediction
│   ├── llm_stage1.py       # Feature extraction (Gemini)
│   ├── llm_stage2.py       # Interpretation (Gemini)
│   ├── utils.py            # UI labels & helpers
│
├── models/
│   └── house_price_final_pipeline.pkl           # Trained pipeline
│
├── notebooks/
│   ├── AIRealEstateAgent_Pipline.ipynb
│   ├── AIRealEstateAgent.ipynb
│   ├── deployable_pipeline.ipynb
│
├── tests/
│   ├── test_model.py
│   ├── test_prediction.py
│   ├── test_llm_chain.py
│   ├── test_gemini_key.py

├── streamlit_app.py        # UI
├── requirements.txt
├── README.md