from app.llm_stage1 import extract_features_with_fallback

query = """
A house built in 2005, remodeled in 2015, on a 9000 sqft lot.
It has 500 sqft finished basement, 900 sqft total basement,
1200 sqft first floor area, 1800 sqft living area,
2 full bathrooms, a 2-car garage with 450 sqft,
and a good basement.
"""

result = extract_features_with_fallback(query)

print(result.model_dump())