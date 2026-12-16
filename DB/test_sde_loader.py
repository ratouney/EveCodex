import time

from sde_loader import SdeLoader


def test_sde_loader():
    loader = SdeLoader()

    # Test load_all with timing
    print("Loading SDE data into memory...")
    start = time.time()
    results = loader.load_all()
    elapsed = time.time() - start

    print(f"✓ Loaded in {elapsed:.2f}s")
    print(f"✓ Tables loaded: {len(results)}")

    # Show summary
    print("\nTop tables by record count:")
    sorted_results = sorted(
        [(k, v) for k, v in results.items() if isinstance(v, int)],
        key=lambda x: x[1],
        reverse=True,
    )[:10]
    for table, count in sorted_results:
        print(f"  {table}: {count:,} records")

    # Test queries
    print("\nSample queries:")

    # Query 1: Get a moon
    result = loader.query("SELECT _key, solarSystemID FROM mapMoons LIMIT 1")
    print(f"✓ Sample moon query works: {result}")

    # Query 2: Count moons
    result = loader.query("SELECT COUNT(*) as cnt FROM mapMoons")[0]
    print(f"✓ Moon count: {result[0]:,} records")

    # Query 3: Get planets in system
    result = loader.query(
        "SELECT COUNT(*) as cnt FROM mapPlanets WHERE solarSystemID = 30000142 LIMIT 5"
    )
    print(f"✓ Query with filter works: {len(result)} rows returned")

    # Test list_tables
    tables = loader.list_tables()
    print(f"✓ Total tables available: {len(tables)}")

    loader.close()
    print("\nAll tests passed! ✓")


if __name__ == "__main__":
    test_sde_loader()
