# Tests

`npm test` starts everything from the main folder:

| Tests | What they check |
| --- | --- |
| `tests/clients.property.test.js` | The Node.js client with random prices, amounts and broken answers |
| `tests/python.test.mjs` | Starts the four Python test files below |
| `sdk/tests/` | Both one-file clients against a local copy of the API, and the public price if the network is there |
| `mcp/tests/` | The MCP server |
| `tools/tests/` | The data files, the fee study, the price card and the helper that opens web addresses |

No test needs an API key, and none sends an order.
