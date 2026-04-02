from app.ml.model_loader import get_model_loader

print("Loading ML model...")
loader = get_model_loader()
print("✅ Model loaded successfully!")
print(f"Model type: {type(loader.reg_model).__name__}")
print(f"Features expected: {loader.feature_order}")