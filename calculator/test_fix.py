#!/usr/bin/env python3

import sys
sys.path.insert(0, '/home/manue/boot_dev/ai_bot/ai-bot/calculator/pkg')

from calculator import Calculator

def test_expression(expression, expected):
    calc = Calculator()
    result = calc.evaluate(expression)
    print(f"{expression} = {result}")
    assert result == expected, f"Expected {expected}, got {result}"
    print("✓ PASS")

if __name__ == "__main__":
    # Test cases
    test_expression("3 + 7 * 2", 17)  # This was the bug
    test_expression("10 + 2 * 6", 22)
    test_expression("10 * 2 + 6", 26)
    test_expression("10 + 2 + 6", 18)
    test_expression("10 - 2 - 6", 2)
    test_expression("10 - 2 * 6", -2)  # 10 - (2 * 6) = -2
    print("All tests passed!")