from app.model_loader import load_model

model = load_model()
print(type(model))
print(model)

if hasattr(model, "feature_names_in_"):
    print("feature_names_in_:", model.feature_names_in_)