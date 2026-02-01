from parser import find_name_and_price

# product_link = input("Enter the product link: ")
product_link = "https://telemart.ua/ua/products/hexo-gaming-mainstream-pro-hgmp-7500fn5060ti-32s1tbk-black/"

product_data = find_name_and_price(product_link)
if product_data["name"] is None:
    print("The product name was not found.")
elif product_data["price"] is None:
    print("The product price was not found.")
else:
    print(f"The price of {product_data['name']} is {product_data['price']:,}₴.")