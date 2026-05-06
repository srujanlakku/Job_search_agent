import sys
import os

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import clean_text

def test_clean_text():
    raw_text = "Hello    World\n\nThis is\ta   test.   "
    expected = "Hello World This is a test."
    assert clean_text(raw_text) == expected
    print("Clean text test passed!")

if __name__ == "__main__":
    test_clean_text()
