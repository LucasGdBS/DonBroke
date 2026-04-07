from don_broke.logging_config import LoggingConfig

logger = LoggingConfig.get_logger(__name__)

def test_consecutive_pages(load_page_soup, extract_ear_phone_price):
    # Verifies that the same product returns the expected price across consecutive different layouts.
    pages = [
        "ecommerce_v1.html",
        "ecommerce_v2.html", 
        "ecommerce_v3.html",
    ]

    for page in pages:
        logger.info(f"-=-=-Processing page: {page}-=-=-")
        soup = load_page_soup(page)
        price = extract_ear_phone_price(soup)
        logger.info(f"Extracted price for {page}: {price}")
        expected_price = "R$ 799,00"
        assert price == expected_price, f"Expected price {expected_price} but got {price} for {page}"

def test_new_layout(load_page_soup, extract_ear_phone_price):
    # Ensures extraction still works after a page layout complete change.
    page = "ecommerce_v4_new_layout.html"

    logger.info(f"-=-=-Processing new layout page: {page}-=-=-")
    soup = load_page_soup(page)
    price = extract_ear_phone_price(soup)

    logger.info(f"Extracted price for {page}: {price}")
    expected_price = "R$ 799,00"
    assert price == expected_price, f"Expected price {expected_price} but got {price} for {page}"

def test_more_headphones(load_page_soup, extract_ear_phone_price):
    # Confirms the parser picks the correct item when there are more similar products.
    page = "ecommerce_v5_more_headphones.html"

    logger.info(f"-=-=-Processing page with more headphones: {page}-=-=-")
    soup = load_page_soup(page)
    price = extract_ear_phone_price(soup)

    logger.info(f"Extracted price for {page}: {price}")
    expected_price = "R$ 799,00"
    assert price == expected_price, f"Expected price {expected_price} but got {price} for {page}"

def test_no_headphones(load_page_soup, extract_ear_phone_price):
    # Validates that an exception is raised when the target product is not on the page.
    page = "ecommerce_v6_no_headphones.html"

    logger.info(f"-=-=-Processing page with no headphones: {page}-=-=-")
    soup = load_page_soup(page)
    try:
        price = extract_ear_phone_price(soup)
        assert False, f"Expected ValueError for {page} but got price {price}"
    except ValueError as e:
        logger.info(f"Correctly raised ValueError for {page}: {e}")

def test_dynamic_content(load_page_soup, extract_ear_phone_price):
    # Checks whether the price is still extracted on a page with dynamic content.
    page = "ecommerce_v7_dynamic_content.html"

    logger.info(f"-=-=-Processing page with dynamic content: {page}-=-=-")
    soup = load_page_soup(page)
    price = extract_ear_phone_price(soup)

    logger.info(f"Extracted price for {page}: {price}")
    expected_price = "R$ 799,00"
    assert price == expected_price, f"Expected price {expected_price} but got {price} for {page}"
