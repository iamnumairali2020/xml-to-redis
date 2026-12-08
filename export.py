import os
import sys
import json
import redis
import argparse
import xml.etree.ElementTree as ElementTree

def parse_xml(xml_path: str) -> dict:
    """Parses the XML file and returns a dictionary of Redis key-value pairs."""
    tree = ElementTree.parse(xml_path)
    root = tree.getroot()

    data_to_save = {}

    # 1. Extract subdomains into a JSON list
    subdomains = [
        elem.text.strip()
        for elem in root.findall("./subdomains/subdomain")
        if elem.text and elem.text.strip()
    ]
    data_to_save["subdomains"] = json.dumps(subdomains)

    # 2. Extract cookies into "cookie:%NAME%:%HOST%" keys
    for cookie in root.findall("./cookies/cookie"):
        name = cookie.attrib.get("name", "").strip()
        host = cookie.attrib.get("host", "").strip()
        value = cookie.text.strip() if cookie.text else ""

        if name and host:
            key = f"cookie:{name}:{host}"
            data_to_save[key] = value

    return data_to_save

def save_to_redis(redis_client: redis.Redis, data: dict, verbose: bool = False) -> list:
    """Saves key-value pairs to Redis using a pipeline and optionally prints keys."""
    saved_keys = []
    pipe = redis_client.pipeline()

    for key, value in data.items():
        pipe.set(key, value)
        saved_keys.append(key)

    pipe.execute()

    if verbose:
        for key in saved_keys:
            print(key)

    return saved_keys

def main():
    parser = argparse.ArgumentParser(description="Export XML config data to Redis.")
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("xml_path")
    args = parser.parse_args()

    if not os.path.isfile(args.xml_path):
        print(f"FileNotFoundError: File not found at '{args.xml_path}'", file=sys.stderr)
        sys.exit(1)

    redis_host = os.getenv("REDIS_HOST", "localhost")
    redis_port = int(os.getenv("REDIS_PORT", 6379))

    client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

    data = parse_xml(args.xml_path)
    save_to_redis(client, data, verbose=args.verbose)


if __name__ == "__main__":
    main()