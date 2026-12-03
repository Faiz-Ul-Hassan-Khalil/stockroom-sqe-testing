VALID_PRODUCT = {
    "sku": "ACC-KB-0012",
    "name": "Logitech MK270 Wireless Combo",
    "category_id": "1",
    "supplier_id": "1",
    "unit": "pcs",
    "cost_price": "1450",
    "selling_price": "1795",
    "reorder_level": "10",
    "location": "R1-B01",
    "description": "Wireless keyboard and mouse combo",
}


def test_TC07_create_product_with_valid_details(as_manager, app):
    """TC-07: Verify that a manager can create a product successfully."""
    from tests.conftest import get_product

    response = as_manager.post("/products/new", data=VALID_PRODUCT)

    assert response.status_code == 302

    with app.app_context():
        product = get_product("ACC-KB-0012")
        assert product.name == "Logitech MK270 Wireless Combo"
        assert product.cost_price == 1450
        assert product.selling_price == 1795
        assert product.quantity == 0


def test_TC08_reject_invalid_product_sku(as_manager):
    """TC-08: Verify that an incorrectly formatted SKU is rejected."""
    invalid_product = {**VALID_PRODUCT, "sku": "KEYBOARD-1"}

    response = as_manager.post("/products/new", data=invalid_product)

    assert response.status_code == 200
    assert b"Use the format ABC-DE-1234" in response.data


def test_TC09_reject_selling_price_below_cost(as_manager):
    """TC-09: Verify that selling price cannot be lower than cost price."""
    invalid_product = {
        **VALID_PRODUCT,
        "cost_price": "1500",
        "selling_price": "1000",
    }

    response = as_manager.post("/products/new", data=invalid_product)

    assert response.status_code == 200
    assert b"can&#39;t be lower than the cost price" in response.data
