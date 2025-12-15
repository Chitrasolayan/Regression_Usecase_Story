import pandas as pd
import random

def generate_test_cases():
    modules = [
        "Authentication", "Home Page", "Search", "Product Listing Page (PLP)", 
        "Product Detail Page (PDP)", "Cart", "Checkout", "Payment", 
        "My Orders", "Profile", "Wishlist", "Customer Support", "Notifications"
    ]
    
    user_types = ["Guest User", "Registered User", "Flipkart Plus Member"]
    platforms = ["Desktop Web", "Mobile Web", "Android App", "iOS App"]
    
    # Define specific functionalities and scenarios for each module to ensure relevance
    module_details = {
        "Authentication": {
            "functionalities": ["Login", "Signup", "Forgot Password", "OTP Verification", "Logout"],
            "scenarios": [
                "Verify with valid credentials", "Verify with invalid password", "Verify with non-existent user",
                "Verify with empty fields", "Verify OTP resend functionality", "Verify session timeout",
                "Verify 'Keep me signed in' checkbox", "Verify social login (Google)", "Verify social login (Facebook)"
            ]
        },
        "Home Page": {
            "functionalities": ["Banner", "Categories", "Top Offers", "Footer", "Header"],
            "scenarios": [
                "Verify banner carousel auto-scroll", "Verify clicking banner redirects correctly",
                "Verify category dropdown expansion", "Verify 'Top Offers' section loads",
                "Verify footer links are clickable", "Verify search bar visibility",
                "Verify notification icon visibility", "Verify cart icon badge count"
            ]
        },
        "Search": {
            "functionalities": ["Keyword Search", "Voice Search", "Image Search", "Recent Searches", "Auto-suggest"],
            "scenarios": [
                "Verify search with valid product name", "Verify search with misspelled keyword",
                "Verify search with alphanumeric characters", "Verify voice search input",
                "Verify image search upload", "Verify auto-suggestions appear",
                "Verify clicking recent search item", "Verify search result count accuracy"
            ]
        },
        "Product Listing Page (PLP)": {
            "functionalities": ["Filters", "Sorting", "Pagination", "Product Grid", "Compare"],
            "scenarios": [
                "Verify filter by price range", "Verify filter by brand", "Verify filter by customer rating",
                "Verify sort by Price: Low to High", "Verify sort by Price: High to Low", "Verify sort by Newest First",
                "Verify pagination next page", "Verify product image loading", "Verify 'Add to Compare' checkbox"
            ]
        },
        "Product Detail Page (PDP)": {
            "functionalities": ["Image Gallery", "Price Info", "Specifications", "Reviews", "Q&A", "Buy Now", "Add to Cart"],
            "scenarios": [
                "Verify image zoom functionality", "Verify price display matches PLP",
                "Verify pincode availability check", "Verify 'Buy Now' button functionality",
                "Verify 'Add to Cart' button functionality", "Verify reading customer reviews",
                "Verify posting a question", "Verify checking bank offers"
            ]
        },
        "Cart": {
            "functionalities": ["Item List", "Price Details", "Quantity Update", "Remove Item", "Save for Later"],
            "scenarios": [
                "Verify increasing item quantity", "Verify decreasing item quantity",
                "Verify removing item from cart", "Verify 'Save for Later' functionality",
                "Verify total price calculation", "Verify delivery charges application",
                "Verify 'Place Order' button"
            ]
        },
        "Checkout": {
            "functionalities": ["Address Selection", "Order Summary", "Payment Options"],
            "scenarios": [
                "Verify adding a new address", "Verify editing existing address",
                "Verify selecting default address", "Verify order summary details",
                "Verify continuing to payment screen", "Verify applying discount code"
            ]
        },
        "Payment": {
            "functionalities": ["Credit/Debit Card", "UPI", "Net Banking", "EMI", "COD", "Gift Card"],
            "scenarios": [
                "Verify payment with valid card details", "Verify payment with invalid CVV",
                "Verify payment with expired card", "Verify UPI payment flow",
                "Verify Net Banking bank selection", "Verify COD availability check",
                "Verify applying Gift Card balance"
            ]
        },
        "My Orders": {
            "functionalities": ["Order History", "Order Details", "Track Order", "Cancel Order", "Return/Exchange"],
            "scenarios": [
                "Verify viewing past orders", "Verify viewing order details",
                "Verify tracking shipment status", "Verify cancelling an active order",
                "Verify initiating a return request", "Verify downloading invoice"
            ]
        },
        "Profile": {
            "functionalities": ["Personal Info", "Manage Addresses", "PAN Card Info", "Saved Cards"],
            "scenarios": [
                "Verify updating name", "Verify updating mobile number",
                "Verify adding a new saved address", "Verify deleting a saved address",
                "Verify uploading PAN card details", "Verify deleting saved card"
            ]
        },
        "Wishlist": {
            "functionalities": ["View Wishlist", "Add to Cart from Wishlist", "Remove from Wishlist"],
            "scenarios": [
                "Verify viewing wishlist items", "Verify moving item to cart",
                "Verify removing item from wishlist", "Verify wishlist sharing"
            ]
        },
        "Customer Support": {
            "functionalities": ["Help Center", "Chat Support", "Callback Request"],
            "scenarios": [
                "Verify navigating to Help Center", "Verify starting a chat session",
                "Verify requesting a callback", "Verify viewing FAQs"
            ]
        },
        "Notifications": {
            "functionalities": ["Order Updates", "Offer Alerts", "App Updates"],
            "scenarios": [
                "Verify receiving order shipped notification", "Verify receiving order delivered notification",
                "Verify clicking notification redirects correctly"
            ]
        }
    }

    test_cases = []
    tc_counter = 1

    # Target roughly 3000 test cases
    # We will loop until we hit the count
    
    while len(test_cases) < 3000:
        for module, details in module_details.items():
            for func in details["functionalities"]:
                for scenario in details["scenarios"]:
                    for user in user_types:
                        for platform in platforms:
                            if len(test_cases) >= 3000:
                                break
                            
                            tc_id = f"TC-FLIPKART-{tc_counter:04d}"
                            
                            # Add some variation to description
                            description = f"{scenario} for {func} in {module} module as a {user} on {platform}"
                            
                            test_cases.append({
                                "Test ID": tc_id,
                                "Module": module,
                                "Functionality": func,
                                "User Type": user,
                                "Platform": platform,
                                "Description": description,
                                "Expected Result": "System should behave as expected according to requirements."
                            })
                            tc_counter += 1
                    if len(test_cases) >= 3000:
                        break
                if len(test_cases) >= 3000:
                    break
            if len(test_cases) >= 3000:
                break
    
    # Create DataFrame
    df = pd.DataFrame(test_cases)
    
    # Export to Excel
    output_file = "flipkart_test_cases_3000.xlsx"
    df.to_excel(output_file, index=False)
    print(f"Successfully generated {len(df)} test cases and saved to '{output_file}'")

if __name__ == "__main__":
    generate_test_cases()
