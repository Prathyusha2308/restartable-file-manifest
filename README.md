# Restartable File Manifest Loader

Load CSV batches transactionally by content hash and verify that failed deliveries leave no partial data.

## Run and verify

Use Python 3.12+. Run `python demo.py` from this folder. The demo checks its results before printing them. Fixtures are synthetic and included in the script.

## Sample output

```text
One staged row, one committed delivery, zero partial rows after failure.
```
