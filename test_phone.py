import re
import pytest


def is_valid_phone(phone):
    """校验中国大陆手机号：字符串、11 位、1[3-9] 开头的号段"""
    return isinstance(phone, str) and bool(re.fullmatch(r"1[3-9]\d{9}", phone))


phone_test_data = [
    ("13800138000", True),     # 正确手机号
    ("19900139000", True),     # 正确号段
    ("1380013", False),        # 长度不足
    ("1380013800a", False),    # 包含字母
    ("00000000000", False),    # 非法号段
    ("12800138000", False),    # 非法号段
    (13800138000, False),      # 数字类型（不是字符串）
]

@pytest.mark.parametrize("phone,expected_result", phone_test_data)
def test_phone_check(phone, expected_result):
    assert is_valid_phone(phone) == expected_result
