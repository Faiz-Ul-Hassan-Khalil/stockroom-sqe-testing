def create_user(client, username):
    return client.post(
        "/admin/users/new",
        data={
            "username": username,
            "full_name": "Test User",
            "email": "",
            "role": "staff",
            "password": "Welcome2026",
        },
    )


def test_TC03_username_length_boundaries(as_admin):
    """TC-03: Test username minimum and maximum length boundaries."""

    # Below minimum: 2 characters
    response = create_user(as_admin, "ab")
    assert response.status_code == 200

    # Minimum valid length: 3 characters
    response = create_user(as_admin, "abc")
    assert response.status_code == 302

    # Maximum valid length: 40 characters
    response = create_user(as_admin, "a" * 40)
    assert response.status_code == 302

    # Above maximum: 41 characters
    response = create_user(as_admin, "b" * 41)
    assert response.status_code == 200


def test_TC04_invalid_username_format(as_admin):
    """TC-04: Verify that usernames with unsupported characters are rejected."""
    response = create_user(as_admin, "bad-name")

    assert response.status_code == 200
    assert b"Use lowercase letters, numbers, dots or underscores." in response.data


def test_TC05_duplicate_username(as_admin):
    """TC-05: Verify that an existing username cannot be registered again."""
    response = create_user(as_admin, "staff")

    assert response.status_code == 200
    assert b"That username is taken." in response.data
