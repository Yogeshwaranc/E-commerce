import re


def detect_marketplace(url):
    url = url.lower()

    if "amazon.in" in url or "amazon.com" in url or "/dp/" in url:
        return "Amazon"

    if "flipkart.com" in url:
        return "Flipkart"

    return None


def extract_product_id(url):
    # Amazon: match /dp/ followed by 10 alphanumeric characters
    amazon = re.search(r"/dp/([A-Za-z0-9]{10})", url)
    if amazon:
        return amazon.group(1).upper()

    # Flipkart: match pid= followed by alphanumeric characters, or path segments starting with itm
    flipkart_pid = re.search(r"pid=([A-Za-z0-9]+)", url)
    if flipkart_pid:
        return flipkart_pid.group(1).upper()

    flipkart_itm = re.search(r"/p/(itm[A-Za-z0-9]+)", url)
    if flipkart_itm:
        return flipkart_itm.group(1).upper()

    return None