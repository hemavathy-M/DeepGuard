# test_setup.py
# DeepGuard - Setup Verification File

print("=" * 50)
print("   DeepGuard Setup Test")
print("=" * 50)

import sys
print(f"\n✅ Python Version: {sys.version[:6]}")

import importlib

libraries = {
    "cv2":          "OpenCV",
    "numpy":        "NumPy",
    "ultralytics":  "Ultralytics YOLOv8",
    "PIL":          "Pillow",
    "flask":        "Flask",
    "pandas":       "Pandas",
    "matplotlib":   "Matplotlib",
    "pygame":       "Pygame",
    "torch":        "PyTorch",
    "tensorflow":   "TensorFlow",
    "streamlit":    "Streamlit",
}

all_good = True

for module, name in libraries.items():
    try:
        lib = importlib.import_module(module)
        version = getattr(lib, '__version__', 'installed')
        print(f"✅ {name}: {version}")
    except ImportError:
        print(f"❌ {name}: NOT installed")
        all_good = False

print("\n" + "=" * 50)
if all_good:
    print("🎉 ALL LIBRARIES READY!")
    print("   DeepGuard is ready to build!")
else:
    print("⚠️  Some libraries missing - check above")
print("=" * 50)