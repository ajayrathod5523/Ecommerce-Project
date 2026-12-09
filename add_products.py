
from app import app, db, Product

new_products = [
    Product(
        name="Wireless Earbuds",
        description="High quality wireless earbuds",
        price=1499,
        image="/static/images/earbuds.jpg"
    ),
    Product(
        name="Laptop",
        description="Powerful laptop for work",
        price=45999,
        image="/static/images/laptop.jpg"
    ),
    Product(
        name="Water Bottle",
        description="Stainless steel water bottle",
        price=499,
        image="/static/images/water_bottle.jpg"
    ),
    Product(
        name="Sunglasses",
        description="Stylish sunglasses",
        price=799,
        image="/static/images/sunglasses.jpg"
    ),
    Product(
        name="Gaming Keyboard",
        description="RGB gaming keyboard with comfortable keys",
        price=1999,
        image="/static/images/keyboard.jpg"
    ),
    Product(
        name="Wireless Mouse",
        description="Smooth and comfortable wireless mouse",
        price=699,
        image="/static/images/mouse.jpg"
    ),
    Product(
        name="Bluetooth Speaker",
        description="Portable speaker with powerful sound",
        price=1299,
        image="/static/images/speaker.jpg"
    ),
    Product(
        name="Power Bank",
        description="10000mAh fast charging power bank",
        price=1499,
        image="/static/images/powerbank.jpg"
    )
]

with app.app_context():
    for item in new_products:
        existing = Product.query.filter_by(
            name=item.name
        ).first()

        if existing is None:
            db.session.add(item)

    db.session.commit()

    print("Four more new products added successfully!")
