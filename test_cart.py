def calculate_total(price, count):
    if count > 10:
        return round(price * count * 0.9, 2)
    return round(price * count, 2)


class TestCart:
    def test_normal_count(self):
        assert calculate_total(100, 1) == 100
        assert calculate_total(100, 5) == 500

    def test_discount_boundary(self):
        # 10 件是折扣临界值，不打折；11 件起打九折
        assert calculate_total(100, 10) == 1000
        assert calculate_total(100, 11) == 990

    def test_zero_count(self):
        assert calculate_total(100, 0) == 0

    def test_float_price(self):
        assert calculate_total(99.9, 11) == 989.01
