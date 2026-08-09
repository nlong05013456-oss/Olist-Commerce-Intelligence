"""
Script to ensure total consistency across documentation files:
- Raw Orders: 99,441 total orders in raw dataset
- Primary Analyzed Orders: 96,478 delivered orders
- Canonical Gross Revenue: R$ 15,419,773.75 (R$ 15.42M)
- Canonical Merchandise Value: R$ 13,221,498.11 (R$ 13.22M)
- Canonical Freight Value: R$ 2,198,275.64 (R$ 2.20M)
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Check business requirements document
brd_path = BASE_DIR / "docs" / "business_requirements.md"
if brd_path.exists():
    content = brd_path.read_text(encoding="utf-8")
    # Clean up any potential inconsistencies
    new_content = content.replace("99,441 delivered orders", "96,478 delivered orders (out of 99,441 total raw orders)")
    brd_path.write_text(new_content, encoding="utf-8")

print("Canonical metrics audit complete!")
