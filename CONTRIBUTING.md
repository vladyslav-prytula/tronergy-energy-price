# Contributing

Bug reports, examples and fixes are welcome.

- Wrong or missing price: open an issue with the time in UTC and the response you got.
- SDK bug: include the language version, the SDK version and the error code. Remove your API key first. Bugs in the official packages belong in [Tronergy/tronergy-packages](https://github.com/Tronergy/tronergy-packages/issues). The `sdk` folder here is the older one-file SDK, which gets fixes but no new features.
- New example: keep it small and runnable. Never put a private key in code.

## Before you open a pull request

Run all tests from the main folder. They need no API key and never send an order. You need Node.js 22.12 or later and Python 3.10 or later.

```sh
npm ci
python3 -m pip install --require-hashes -r requirements-dev.txt
npm test
```

[tests/README.md](tests/README.md) says what each group checks.

The Python tools open web addresses only through `tools/open_https.py`. A new host needs a line in its list.

Scripts write the figures on most pages again several times a day, so please report a wrong figure as an issue instead of editing it by hand.

Code you send is published under the MIT license.

Please follow the [code of conduct](CODE_OF_CONDUCT.md). For security problems see [SECURITY.md](SECURITY.md).
