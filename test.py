import pytest
from unittest.mock import MagicMock

from main import Product, Cart, PaymentGateway, ValidationError


# Product

def test_product_valid():

    p = Product("Ноутбук", 75000.0, 5)
    assert p.name == "Ноутбук"
    assert p.price == 75000.0
    assert p.stock == 5


def test_product_empty_name_raises():

    with pytest.raises(ValidationError, match="Название"):
        Product("", 100.0, 1)


def test_product_none_name_raises():

    with pytest.raises(ValidationError, match="Название"):
        Product(None, 100.0, 1)


def test_product_negative_price_raises():

    with pytest.raises(ValidationError, match="Цена"):
        Product("Мышь", -10.0, 1)


def test_product_zero_price_allowed():

    p = Product("Пробник", 0.0, 10)
    assert p.price == 0.0


def test_product_negative_stock_raises():

    with pytest.raises(ValidationError, match="Количество"):
        Product("Клавиатура", 100.0, -1)


# Cart

def test_cart_starts_empty():

    cart = Cart()
    assert cart.is_empty() is True
    assert cart.total() == 0.0


def test_cart_add_single_item():

    cart = Cart()
    cart.add(Product("A", 100.0, 10), 3)
    assert cart.total() == 300.0
    assert len(cart.items) == 1


def test_cart_add_multiple_items_total():

    cart = Cart()
    cart.add(Product("A", 100.0, 10), 2)
    cart.add(Product("B", 50.0, 10), 1)
    assert cart.total() == 250.0


def test_cart_add_default_quantity_is_one():

    cart = Cart()
    cart.add(Product("A", 100.0, 10))
    assert cart.total() == 100.0


def test_cart_add_zero_quantity_raises():

    cart = Cart()
    with pytest.raises(ValidationError, match="Количество"):
        cart.add(Product("A", 100.0, 10), 0)


def test_cart_add_negative_quantity_raises():

    cart = Cart()
    with pytest.raises(ValidationError, match="Количество"):
        cart.add(Product("A", 100.0, 10), -1)


def test_cart_add_insufficient_stock_raises():

    cart = Cart()
    with pytest.raises(ValidationError, match="Недостаточно"):
        cart.add(Product("A", 100.0, 1), 5)


def test_cart_add_exact_stock_allowed():

    cart = Cart()
    cart.add(Product("A", 100.0, 5), 5)
    assert cart.total() == 500.0


def test_cart_clear():

    cart = Cart()
    cart.add(Product("A", 100.0, 10), 2)
    assert cart.is_empty() is False
    cart.clear()
    assert cart.is_empty() is True
    assert cart.total() == 0.0



# PaymentGateway

def test_gateway_negative_amount_raises():

    gw = PaymentGateway()
    with pytest.raises(ValidationError, match="положительной"):
        gw.charge(-100, "tok_1")


def test_gateway_zero_amount_raises():

    gw = PaymentGateway()
    with pytest.raises(ValidationError, match="положительной"):
        gw.charge(0, "tok_1")


def test_gateway_empty_token_raises():

    gw = PaymentGateway()
    with pytest.raises(ValidationError, match="Токен"):
        gw.charge(100, "")


def test_gateway_none_token_raises():

    gw = PaymentGateway()
    with pytest.raises(ValidationError, match="Токен"):
        gw.charge(100, None)


def test_gateway_success_returns_dict():

    gw = PaymentGateway()
    result = gw.charge(500.0, "tok_abc")
    assert isinstance(result, dict)
    assert result["status"] == "success"


def test_gateway_success_has_transaction_id():

    gw = PaymentGateway()
    result = gw.charge(500.0, "tok_abc")
    assert "transaction_id" in result
    assert result["transaction_id"] != ""


# Mock-объекты

def test_mock_gateway_charge_called_once():

    mock_gw = MagicMock()
    mock_gw.charge.return_value = {"status": "success", "transaction_id": "tx_1"}

    mock_gw.charge(1000.0, "tok_test")

    mock_gw.charge.assert_called_once()


def test_mock_gateway_called_with_args():

    mock_gw = MagicMock()
    mock_gw.charge.return_value = {"status": "success", "transaction_id": "tx_2"}

    mock_gw.charge(1000.0, "tok_test")

    mock_gw.charge.assert_called_once_with(1000.0, "tok_test")


def test_mock_gateway_returns_custom_data():

    mock_gw = MagicMock()
    mock_gw.charge.return_value = {"status": "success", "transaction_id": "tx_custom"}

    result = mock_gw.charge(500.0, "tok")

    assert result["transaction_id"] == "tx_custom"


def test_mock_gateway_simulates_error():

    mock_gw = MagicMock()
    mock_gw.charge.side_effect = ValidationError("банк отклонил")

    with pytest.raises(ValidationError, match="отклонил"):
        mock_gw.charge(500.0, "tok")



    # pytest test.py -v
    # pytest test.py --cov=main --cov-report=term-missing