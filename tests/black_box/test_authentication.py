from tests.conftest import PASSWORD, login


def test_TC01_login_with_valid_credentials(client):
    """TC-01: Verify that a user can log in with valid credentials."""
    response = login(client, "staff")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    assert client.get("/").status_code == 200


def test_TC02_login_with_invalid_credentials(client):
    """TC-02: Verify that invalid credentials are rejected."""
    wrong_password = login(client, "staff", "WrongPassword123")
    unknown_user = login(client, "unknown_user", "WrongPassword123")

    assert wrong_password.status_code == 401
    assert unknown_user.status_code == 401
    assert b"Invalid username or password." in wrong_password.data
    assert b"Invalid username or password." in unknown_user.data


def test_TC06_account_lockout_after_five_failed_attempts(client):
    """TC-06: Verify that five consecutive failed attempts lock the account."""
    for _ in range(5):
        response = login(client, "staff", "WrongPassword123")

    assert response.status_code == 401
    assert b"locked for 15 minutes" in response.data

    # Correct credentials must also be rejected while the account is locked.
    response = login(client, "staff", PASSWORD)

    assert response.status_code == 401
    assert b"account is locked" in response.data
