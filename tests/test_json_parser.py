import sys
import os

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import extract_json_from_text

def test_json_parsing():
    # Test 1: Pure JSON
    json_str = '{"key": "value"}'
    assert extract_json_from_text(json_str) == {"key": "value"}
    
    # Test 2: Fenced JSON
    fenced_json = "```json\n{\"key\": \"value\"}\n```"
    assert extract_json_from_text(fenced_json) == {"key": "value"}
    
    # Test 3: JSON with extra text
    extra_text = "Here is the result: {\"key\": \"value\"} hope it helps."
    assert extract_json_from_text(extra_text) == {"key": "value"}
    
    # Test 4: Invalid JSON
    invalid_json = "This is not json { key: value }"
    assert extract_json_from_text(invalid_json) is None
    
    # Test 5: JSON Array
    array_json = '[{"id": 1}, {"id": 2}]'
    assert extract_json_from_text(array_json) == [{"id": 1}, {"id": 2}]

    print("All JSON parsing tests passed!")

if __name__ == "__main__":
    test_json_parsing()
