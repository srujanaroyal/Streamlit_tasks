def generate_bill_text(cart, total):
    bill = "🧾 SHOP BILL\n"
    bill += "-" * 30 + "\n"
    for item in cart:
        bill += f"{item['name']} x {item['qty']} = ₹{item['subtotal']}\n"
    bill += "-" * 30 + "\n"
    bill += f"TOTAL: ₹{total}\n"
    bill += "Thank you! 😊"
    return bill
