from tests.conftest import get_product


def test_TC10_stock_in_requires_supplier_and_reference(as_staff):
    """TC-10: Verify that stock-in requires both supplier and reference."""

    base_data = {
        "kind": "in",
        "product_id": "1",
        "quantity": "2",
        "supplier_id": "1",
        "reference": "INV-2026-001",
    }

    # Both fields missing
    response = as_staff.post(
        "/stock/new",
        data={**base_data, "supplier_id": "0", "reference": ""},
    )
    assert response.status_code == 200
    assert b"Pick the supplier this stock came from." in response.data
    assert b"Enter the supplier invoice or challan number." in response.data

    # Supplier missing
    response = as_staff.post(
        "/stock/new",
        data={**base_data, "supplier_id": "0"},
    )
    assert response.status_code == 200
    assert b"Pick the supplier this stock came from." in response.data

    # Reference missing
    response = as_staff.post(
        "/stock/new",
        data={**base_data, "reference": ""},
    )
    assert response.status_code == 200
    assert b"Enter the supplier invoice or challan number." in response.data

    # Both fields supplied
    response = as_staff.post("/stock/new", data=base_data)
    assert response.status_code == 302


def test_TC11_stock_out_cannot_exceed_available_quantity(as_staff, app):
    """TC-11: Verify that stock-out cannot exceed the available quantity."""

    response = as_staff.post(
        "/stock/new",
        data={
            "kind": "out",
            "product_id": "1",
            "quantity": "11",
        },
    )

    assert response.status_code == 200
    assert b"Only 10 pcs" in response.data

    with app.app_context():
        assert get_product().quantity == 10


def test_TC12_zero_quantity_adjustment_is_rejected(as_manager, app):
    """TC-12: Verify that a zero-quantity stock adjustment is rejected."""

    response = as_manager.post(
        "/stock/new",
        data={
            "kind": "adjust",
            "product_id": "1",
            "quantity": "0",
            "reason": "count",
        },
    )

    assert response.status_code == 200
    assert b"An adjustment has to change the quantity." in response.data

    with app.app_context():
        assert get_product().quantity == 10
