import pytest
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from refactored_code import process_data

def test_process_data():
    # Test case 1: Active item with value > 10
    data = [
        {'active': True, 'value': 15, 'type': 'A'},
        {'active': True, 'value': 11, 'type': 'B', 'status': 'urgent'},
        {'active': True, 'value': 15, 'type': 'B', 'status': 'not urgent'}
    ]
    expected_result = [30, 33, 22.5]
    assert process_data(data) == expected_result

    # Test case 2: Active item with value <= 10
    data = [
        {'active': True, 'value': 10, 'type': 'A'},
        {'active': True, 'value': 5, 'type': 'B', 'status': 'urgent'},
        {'active': True, 'value': 5, 'type': 'B', 'status': 'not urgent'}
    ]
    expected_result = [10, 5, 5]
    assert process_data(data) == expected_result

    # Test case 3: Active item with value < 0
    data = [
        {'active': True, 'value': -5, 'type': 'A'},
        {'active': True, 'value': 5, 'type': 'B', 'status': 'urgent'},
        {'active': True, 'value': 5, 'type': 'B', 'status': 'not urgent'}
    ]
    expected_result = [0, 5, 5]
    assert process_data(data) == expected_result

    # Test case 4: Inactive item
    data = [
        {'active': False, 'value': -5, 'type': 'A'},
        {'active': False, 'value': 5, 'type': 'B', 'status': 'urgent'},
        {'active': False, 'value': 5, 'type': 'B', 'status': 'not urgent'}
    ]
    expected_result = []
    assert process_data(data) == expected_result

    # Test case 5: Empty data
    data = []
    expected_result = []
    assert process_data(data) == expected_result

    # Test case 6: Item with type 'C'
    data = [
        {'active': True, 'value': 15, 'type': 'A'},
        {'active': True, 'value': 5, 'type': 'B', 'status': 'urgent'},
        {'active': True, 'value': 5, 'type': 'C'}
    ]
    expected_result = [30, 5, 5]
    assert process_data(data) == expected_result