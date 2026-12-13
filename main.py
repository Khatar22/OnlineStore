from loguru import logger
from pydantic import BaseModel, Field


class ValidationError(Exception):
    pass


class PaymentResult(BaseModel):
    status: str = "success"
    transaction_id: str = Field(min_length=1)


class Product:

    def __init__(self, name: str, price: float, stock: int):
        if not name:
            raise ValidationError("Название не может быть пустым")
        if price < 0:
            raise ValidationError("Цена не может быть отрицательной")
        if stock < 0:
            raise ValidationError("Количество не может быть отрицательным")

        self.name = name
        self.price = price
        self.stock = stock

        logger.info(f"Создан товар: {name}")


class Cart:

    def __init__(self):
        self.items = []

    def add(self, product: Product, quantity: int = 1):
        if quantity <= 0:
            raise ValidationError("Количество должно быть положительным")
        if product.stock < quantity:
            raise ValidationError(
                f"Недостаточно товара: запрошено {quantity}, "
                f"доступно {product.stock}"
            )

        self.items.append({"product": product, "quantity": quantity})
        logger.info(f"Добавлен товар {product.name}, количество: {quantity}")

    def total(self) -> float:
        return round(
            sum(item["product"].price * item["quantity"] for item in self.items),
            2,
        )

    def is_empty(self) -> bool:
        return len(self.items) == 0

    def clear(self):
        self.items.clear()
        logger.info("Корзина очищена")


class PaymentGateway:

    def charge(self, amount: float, card_token: str) -> dict:
        if amount <= 0:
            raise ValidationError("Сумма должна быть положительной")
        if not card_token:
            raise ValidationError("Токен карты не передан")

        result = PaymentResult(
            status="success",
            transaction_id="tx_real"
        )

        logger.info(f"Платеж успешно обработан. Сумма: {amount}")

        return result.model_dump()


if __name__ == "__main__":
    logger.add("logs/online_store.log", rotation="1 MB")

    product = Product("Ноутбук", 75000.0, 5)

    cart = Cart()
    cart.add(product, 2)

    total = cart.total()

    print(f"Стоимость корзины: {total} руб.")

    gateway = PaymentGateway()
    result = gateway.charge(total, "tok_test")

    print(f"Статус платежа: {result['status']}")
    print(f"Номер транзакции: {result['transaction_id']}")

    logger.info("Работа приложения завершена")
