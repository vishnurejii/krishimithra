# KrishiMitra AI - Pest & Disease Detection Models

Place your trained pest detection model file in this directory.

### Supported File Formats:
1. **PyTorch / TorchScript**: `pest_model.pt`, `best.pt`, `model.pth`
2. **ONNX**: `pest_model.onnx`, `model.onnx`
3. **TensorFlow / Keras**: `pest_model.h5`, `pest_model.keras`

### Optional Class Labels:
If your model requires an external class labels list, place a `labels.txt` or `classes.json` file in this directory:
```json
[
  "Brown Planthopper",
  "Coconut Rhinoceros Beetle",
  "Pepper Quick Wilt",
  "Banana Pseudostem Weevil",
  "Fall Armyworm",
  "Tea Mosquito Bug",
  "Healthy Plant"
]
```

The system automatically detects any model placed in this folder and hot-reloads it without requiring a server restart!

