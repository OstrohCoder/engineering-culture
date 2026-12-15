from legacy.pricing import calculate_order_total


def total_for(price, quantity=1, customer="guest", promo=None, region="local"):
    items = [{"price": price, "quantity": quantity}]
    return calculate_order_total(items, customer, promo, region)


def test_empty_order_costs_nothing():
    assert calculate_order_total([], "guest", None, "local") == 0


def test_line_with_zero_quantity_is_ignored():
    assert total_for(100, quantity=0) == 0


def test_line_with_negative_price_is_ignored():
    items = [{"price": -50, "quantity": 2}, {"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "local") == 100.0


def test_lines_are_summed():
    items = [{"price": 100, "quantity": 1}, {"price": 50, "quantity": 2}]
    assert calculate_order_total(items, "guest", None, "local") == 200.0


def test_nine_items_do_not_get_bulk_discount():
    assert total_for(10, quantity=9) == 90.0


def test_ten_items_get_bulk_discount():
    assert total_for(10, quantity=10) == 95.0


def test_total_of_exactly_500_gets_no_customer_discount():
    assert total_for(500, customer="regular") == 500.0


def test_total_above_500_gets_medium_discount():
    assert total_for(600, customer="regular") == 570.0


def test_total_of_exactly_1000_gets_only_medium_discount():
    assert total_for(1000, customer="regular") == 950.0


def test_total_above_1000_gets_large_discount():
    assert total_for(1200, customer="regular") == 1080.0


def test_vip_gets_medium_discount():
    assert total_for(600, customer="vip") == 540.0


def test_staff_gets_medium_discount():
    assert total_for(600, customer="staff") == 510.0


def test_staff_gets_large_discount():
    assert total_for(1200, customer="staff") == 960.0


def test_unknown_customer_type_gets_no_discount():
    assert total_for(600, customer="guest") == 600.0


def test_welcome_code_takes_five_percent_off():
    assert total_for(100, promo="WELCOME") == 95.0


def test_spring_code_takes_50_off_above_300():
    assert total_for(400, promo="SPRING") == 350.0


def test_spring_code_does_nothing_at_exactly_300():
    assert total_for(300, promo="SPRING") == 300.0


def test_unknown_promo_code_changes_nothing():
    assert total_for(400, promo="NOPE") == 400.0


def test_promo_is_applied_after_customer_discount():
    assert total_for(600, customer="regular", promo="SPRING") == 520.0


def test_national_delivery_costs_60_up_to_800():
    assert total_for(800, region="national") == 860.0


def test_national_delivery_is_free_above_800():
    assert total_for(801, region="national") == 801.0


def test_international_delivery_costs_150_up_to_800():
    assert total_for(800, region="international") == 950.0


def test_international_delivery_costs_100_above_800():
    assert total_for(801, region="international") == 901.0


def test_delivery_threshold_uses_total_after_promo():
    assert total_for(840, promo="SPRING", region="national") == 850.0


def test_vip_gets_large_discount():
    assert total_for(1200, customer="vip") == 1020.0


def test_bulk_discount_applies_per_line_not_to_total_quantity():
    items = [{"price": 10, "quantity": 5}, {"price": 10, "quantity": 5}]
    assert calculate_order_total(items, "guest", None, "local") == 100.0


def test_total_is_rounded_to_two_decimals():
    assert total_for(0.333) == 0.33
