with open("../frontend/app/clinic/page.jsx", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "handleStartIntake" in line:
        print(f"Line {i+1}: {line.strip()}")
