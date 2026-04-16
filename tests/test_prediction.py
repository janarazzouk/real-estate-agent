from app.schemas import ExtractedFeatures
from app.predictor import get_missing_required_fields, features_to_dataframe, predict_price


features = ExtractedFeatures(
    LotArea=9000,
    OverallQual=7,
    YearBuilt=2005,
    YearRemodAdd=2015,
    BsmtFinSF1=500,
    TotalBsmtSF=900,
    FirstFlrSF=1200,
    GrLivArea=1800,
    FullBath=2,
    GarageCars=2,
    GarageArea=450,
    BsmtQual="Gd",
)

print("Missing fields:", get_missing_required_fields(features))
print()
print(features_to_dataframe(features))
print()
print("Prediction:", predict_price(features))