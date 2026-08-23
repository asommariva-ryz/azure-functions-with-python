# Data Model: REQ-06 Third-Party Dependencies

## Entities

### `ExternalDataResponse`

The JSON payload returned by the `GET /api/external-data` endpoint.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `source` | `string` | Identifier of the package used to fetch the data. Always `"requests"` for this function. | `"requests"` |
| `fetched` | `object` | The parsed JSON body returned by the upstream HTTP GET request (https://httpbin.org/get). Structure varies based on the upstream response. | See "Upstream Payload" below |
| `error` | `string` *(optional)* | Human-readable error message if the external request failed. Present only when `source` is `"requests"` and the request could not complete. | `"HTTPSConnectionPool(host='httpbin.org', port=443): Max retries exceeded with url: /get (timeout=5.0)"` |

### Upstream Payload (from https://httpbin.org/get)

The `fetched` field contains the full JSON response from httpbin's GET endpoint. Key fields include:

| Field | Type | Description |
|-------|------|-------------|
| `args` | `object` | URL query parameters (empty `{}` for `GET /get` with no query string) |
| `data` | `string` | Request body (empty `""` for GET requests) |
| `files` | `object` | Uploaded files (empty `{}` for GET) |
| `form` | `object` | Form data (empty `{}` for GET) |
| `headers` | `object` | Request headers including `Accept`, `Host`, `User-Agent` |
| `origin` | `string` | Client's public IP address |
| `url` | `string` | The URL that was fetched (`https://httpbin.org/get`) |

## Relationships

- `ExternalDataResponse` is produced by the `ExternalData` Azure Functions handler.
- The `fetched` sub-entity embeds the upstream httpbin.org GET response verbatim; no explicit cardinality or foreign-key relationship is defined beyond "contains the upstream JSON."

## Validation Rules

- **HTTP status 200**: Always returned, even on network error (the error payload is returned in the JSON body instead).
- **`source` must be `"requests"`**: Verified by ruff lint and manual inspection of the function code.
- **`mimetype` must be `application/json`**: Verified by ruff lint and the `func.HttpResponse` constructor usage.
- **`timeout` on `requests.get()` must be finite**: The handler uses `timeout=5`; this is a code-level constraint, not a runtime validation gate.

## State Transitions

| Condition | `source` | `fetched` | `error` | HTTP status |
|-----------|----------|-----------|---------|-------------|
| Successful request | `"requests"` | Parsed httpbin JSON | `null` (absent) | 200 |
| Network error (timeout, DNS, connection refused) | `"requests"` | `null` (absent) | Descriptive string | 200 |