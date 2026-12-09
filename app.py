
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config["SECRET_KEY"] = "ecommerce123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///shop.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Product Model
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300))
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(500))


# Order Model
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    address = db.Column(db.String(300))
    total = db.Column(db.Float)

# User Model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(300), nullable=False)


# Home Page
@app.route("/")
def home():
    products = Product.query.all()
    return render_template("index.html", products=products)


# Product Details
@app.route("/product/<int:id>")
def product(id):
    product_item = Product.query.get_or_404(id)
    return render_template("product.html", product=product_item)


# Add to Cart
@app.route("/add/<int:id>", methods=["POST"])
def add_to_cart(id):
    Product.query.get_or_404(id)

    cart = session.get("cart", {})
    cart[str(id)] = cart.get(str(id), 0) + 1

    session["cart"] = cart

    return redirect(url_for("home"))


# Cart Page
@app.route("/cart")
def cart():
    cart_data = session.get("cart", {})
    items = []
    total = 0

    for product_id, quantity in cart_data.items():

        item = db.session.get(Product, int(product_id))

        if item:
            subtotal = item.price * quantity
            total += subtotal

            items.append({
                "product": item,
                "quantity": quantity,
                "subtotal": subtotal
            })

    return render_template("cart.html", items=items, total=total)


# Checkout Page
@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    cart_data = session.get("cart", {})

    if not cart_data:
        return redirect(url_for("home"))

    total = 0

    for product_id, quantity in cart_data.items():
        item = db.session.get(Product, int(product_id))

        if item:
            total += item.price * quantity

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        address = request.form.get("address")

        if not name or not email or not address:
            return "Please fill all fields"

        order = Order(
            name=name,
            email=email,
            address=address,
            total=total
        )

        db.session.add(order)
        db.session.commit()

        session["cart"] = {}

        return render_template("success.html", order=order)

    return render_template("checkout.html", total=total)

# Register Page
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if not name or not email or not password or not confirm_password:
            return render_template(
                "register.html",
                error="Please fill all fields."
            )

        if password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match."
            )

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return render_template(
                "register.html",
                error="Email already registered."
            )

        hashed_password = generate_password_hash(password)

        new_user = User(
            name=name,
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        return render_template(
            "register.html",
            success="Registration successful! You can now log in."
        )

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session["user_id"] = user.id
            session["user_name"] = user.name

            return redirect(url_for("home"))

        return render_template(
            "login.html",
            error="Invalid email or password."
        )

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.pop("user_id", None)
    session.pop("user_name", None)

    return redirect(url_for("home"))



# Create Database and Demo Products
with app.app_context():

    db.create_all()

    if Product.query.count() == 0:

        products = [
            Product(
                name="Headphones",
                description="Wireless Bluetooth Headphones",
                price=1499,
                image="static/images/headphone.jpg"
            ),

            Product(
                name="SmartWatch",
                description="Modern Smart Watch",
                price=2299,
                image="static/images/smartwatch.jpg"
            ),

            Product(
                name="Running Shoes",
                description="Comfortable Running Shoes",
                price=1899,
                image="static/images/running_shoes.jpg"
            ),

            Product(
                name="Backpack",
                description="College Travel Backpack",
                price=999,
                image="static/images/backpack.jpg"
            ),
        ]

        db.session.add_all(products)
        db.session.commit()


        
# Remove from Cart
@app.route("/remove/<int:id>", methods=["POST"])
def remove_from_cart(id):

    cart = session.get("cart", {})

    # Remove the selected product
    cart.pop(str(id), None)

    # Save updated cart
    session["cart"] = cart

    return redirect(url_for("cart"))



# Run Application
if __name__ == "__main__":
    app.run(debug=True)
