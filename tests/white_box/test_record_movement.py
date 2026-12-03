from sqlalchemy import func, select

import pytest

from app.extensions import db
from app.inventory import StockError, record_movement
from app.models import MovementType, StockMovement
from tests.conftest import get_product, get_user


@pytest.fixture
def product(ctx):
    return get_product()


@pytest.fixture
def staff(ctx):
    return get_user("staff")


def movement_count():
    return db.session.scalar(
        select(func.count(StockMovement.id))
    )


def test_wb01_archived_product_rejects_movement(product, staff):
    """P1: An archived product must not accept stock movements."""
    product.is_active = False
    db.session.commit()

    with pytest.raises(StockError, match="archived"):
        record_movement(product, MovementType.IN, 5, staff)

    assert get_product().quantity == 10
    assert movement_count() == 0


def test_wb02_insufficient_stock_rolls_back_update(product, staff):
    """P2: Removing more stock than available must raise an error."""
    with pytest.raises(StockError, match="Only 10 pcs"):
        record_movement(product, MovementType.OUT, 11, staff)

    assert get_product().quantity == 10
    assert movement_count() == 0


def test_wb03_successful_movement_with_commit(product, staff):
    """P3: A successful movement must be committed when commit=True."""
    movement = record_movement(
        product,
        MovementType.IN,
        2,
        staff,
        commit=True,
    )

    assert product.quantity == 12
    assert movement.qty_before == 10
    assert movement.qty_after == 12
    assert movement.change == 2

    # Confirm the committed movement can be retrieved from the database.
    saved_movement = db.session.get(StockMovement, movement.id)
    assert saved_movement is not None
    assert get_product().quantity == 12


def test_wb04_successful_movement_without_explicit_commit(
    product, staff, monkeypatch
):
    """P4: commit=False must return the movement without calling commit."""
    commit_calls = []

    def track_commit():
        commit_calls.append(True)

    monkeypatch.setattr(db.session, "commit", track_commit)

    movement = record_movement(
        product,
        MovementType.IN,
        2,
        staff,
        commit=False,
    )

    assert movement is not None
    assert product.quantity == 12
    assert movement.qty_before == 10
    assert movement.qty_after == 12
    assert commit_calls == []

    # Clean up the uncommitted transaction.
    db.session.rollback()
