# XML to Redis Exporter

This is a simple Python CLI application orchestrated with Docker Compose that parses configuration data from an XML file and exports it to Redis. 

## How It Works

1. **CLI Entrypoint (`export.sh`)**: Parses the `-v` (verbose) flag and validates the target XML file path on your host machine. It then resolves the file's absolute path and mounts it read-only into an ephemeral `exporter` container via `docker compose run`.
2. **Service Orchestration (`docker-compose.yml`)**: Starts a `redis:7-alpine` service with a `redis-cli ping` healthcheck, ensuring Redis is ready to accept connections before the Python exporter runs.
3. **XML Parsing (`export.py`)**: Uses Python's built-in `xml.etree.ElementTree` to extract `<subdomain>` and `<cookie>` elements from the XML file.
4. **Atomic Batch Write**: Queues all `SET` commands into a single Redis pipeline (`redis.pipeline()`) to minimize network round-trips, printing each saved key to `stdout` if `-v` is enabled.

## Data Mapping

* **`subdomains`**: Stores a JSON-encoded array of all `<subdomain>` values (e.g., `["http://avast.com", "http://avast.com"]`).
* **`cookie:%NAME%:%HOST%`**: Stores the string value of each `<cookie>` element keyed by its `name` and `host` attributes (e.g., `cookie:dlp-avast:amazon` → `"mmm_amz_dlp_777_ppc_m"`).

## Prerequisites

* [Docker](https://docker.com) and [Docker Compose](https://docker.com)

## Usage

1. Make the wrapper script executable (first time only):
   ```bash
    chmod +x export.sh
    ```
2. Run the export script:
    ```bash
    # v (optional): Prints all keys saved to Redis to stdout.
    ./export.sh -v /path/to/config.xml
    ```

## Running Unit Tests

1. Run the pytest suite (isolated via fakeredis) inside the exporter container:
    ```bash
    docker compose run --rm --entrypoint pytest exporter
    ```

## Inspecting Saved Data & Cleanup

1. To verify keys directly in Redis:
    ```bash
    docker compose exec redis redis-cli GET subdomains
    docker compose exec redis redis-cli GET "cookie:dlp-avast:amazon"
    ```

2. To stop and remove the running Redis container:
    ```bash
    docker compose down
    ```

## AI Disclosure

Gemini AI was employed to help with Docker Compose configuration, as well as the unit tests. All code was reviewed and tested against the provided specifications.