
from src.services.product_service import search_product, check_stock

# Search product using alias
product = search_product("namak")
print("Product Found:", product)

# Check product stock
stock = check_stock("parle g")
print("Stock Details:", stock)
