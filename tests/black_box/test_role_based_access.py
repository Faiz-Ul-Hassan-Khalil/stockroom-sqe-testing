def test_TC16_staff_cannot_access_restricted_operations(as_staff):
    """TC-16: Verify that staff cannot access manager/admin-only operations."""

    # Staff cannot open the product creation page.
    response = as_staff.get("/products/new")
    assert response.status_code == 403

    # Staff cannot perform a stock adjustment.
    response = as_staff.post(
        "/stock/new",
        data={
            "kind": "adjust",
            "product_id": "1",
            "quantity": "-1",
            "reason": "damaged",
        },
    )
    assert response.status_code == 403

    # Staff cannot access user management.
    response = as_staff.get("/admin/users")
    assert response.status_code == 403
