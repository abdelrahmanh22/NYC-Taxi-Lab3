"""January 2021 yellow taxi trips. No database writes."""
from hashlib import sha256
from collections import Counter
import pandas as pd

FILE = 'yellow_tripdata_2021-01.csv.gz'
PICK, END = 'tpep_pickup_datetime', 'tpep_dropoff_datetime'
IDS = ['VendorID', 'passenger_count', 'RatecodeID', 'PULocationID',
       'DOLocationID', 'payment_type']
TYPES = {c: 'Int64' for c in IDS}
TYPES.update({PICK: 'string', END: 'string', 'store_and_fwd_flag': 'string'})


def inspect_sample():
    df = pd.read_csv(FILE, nrows=100)
    with pd.option_context("display.max_columns", None, "display.width", 91):
        print(df.head())
    print(df.dtypes)
    print('Empty in first 100:', df.columns[df.isna().all()].tolist())


def checks(df, seen):
    pickup = pd.to_datetime(df[PICK], errors='coerce')
    end = pd.to_datetime(df[END], errors='coerce')
    fare, miles, riders = df.fare_amount, df.trip_distance, df.passenger_count
    # Hash all fields to keep only compact signatures across chunks. None normalizes different missing-value markers.
    keys = df.astype(object).where(df.notna(), None)
    duplicates = []
    for key in keys.itertuples(index=False, name=None):
        digest = sha256(repr(key).encode()).digest()
        duplicates.append(digest in seen)
        seen.add(digest)
    return {
        'Duplicate after first': pd.Series(duplicates, index=df.index, dtype=bool),
        'Missing or invalid time': pickup.isna() | end.isna(),
        'Pickup outside January': (pickup < '2021-01-01') | (pickup >= '2021-02-01'),
        'Dropoff before pickup': end < pickup,
        'Missing fare or distance': fare.isna() | miles.isna(),
        'Negative fare': fare < 0,
        'Zero fare': fare == 0,
        'Negative distance': miles < 0,
        'Zero distance': miles == 0,
        'Zero passengers': riders.eq(0).fillna(False),
        'Any missing field': df.isna().any(axis=1)
    }


def clean(df, seen=None, issues=None):
    """Return a new frame and disjoint removal counts. Optional state spans chunks."""
    if issues is None:
        issues = checks(df, set() if seen is None else seen)
    keep = pd.Series(True, index=df.index)
    removed = {}
    flags = {'Zero passengers': 'flag_zero_passengers',
             'Any missing field': 'flag_missing'}
    for rule, mask in issues.items():
        if rule in flags:
            removed[rule] = 0
        else:
            removed[rule] = int((keep & mask).sum())
            keep &= ~mask
    result = df.loc[keep].copy()
    for rule, column in flags.items():
        result[column] = issues[rule].loc[keep]
    assert len(result) + sum(removed.values()) == len(df)
    return result, removed


def run():
    profile, seen = {}, set()
    found, removed, flags = Counter(), Counter(), Counter()
    before = after = chunks = 0
    for df in pd.read_csv(FILE, chunksize=100_000, dtype=TYPES):
        chunks += 1
        before += len(df)
        for col, s in df.items():
            stat = profile.setdefault(col, dict(dtype=str(s.dtype), nulls=0,
                                                 minimum=None, maximum=None))
            stat['nulls'] += int(s.isna().sum())
            values = pd.to_datetime(s, errors='coerce') if col in (PICK, END) else s
            if values.notna().any():
                lo, hi = values.min(), values.max()
                if stat['minimum'] is None or lo < stat['minimum']:
                    stat['minimum'] = lo
                if stat['maximum'] is None or hi > stat['maximum']:
                    stat['maximum'] = hi
        issues = checks(df, seen)
        found.update({k: int(m.sum()) for k, m in issues.items()})
        result, counts = clean(df, issues=issues)
        removed.update(counts)
        after += len(result)
        for col in ['flag_missing', 'flag_zero_passengers']:
            flags[col] += int(result[col].sum())
        assert (result.fare_amount > 0).all() and (result.trip_distance > 0).all()
        assert result[PICK].str.startswith('2021-01-').all()
        assert (pd.to_datetime(result[END]) >= pd.to_datetime(result[PICK])).all()
        del result, issues, df
    assert before == 1_369_765 and before - after == sum(removed.values())
    assert len(seen) == before - found['Duplicate after first']
    table = pd.DataFrame.from_dict(profile, orient='index')
    table.insert(2, 'null_%', (100 * table.nulls / before).round(4))
    print(table.to_string())
    print(pd.DataFrame({'raw_matches': dict(found), 'rows_removed': dict(removed)}).to_string())
    print('Chunks:', chunks, ' Before:', before, ' Removed:', before-after, ' After:', after)
    print('Flags on retained rows:', dict(flags))
    print('All validation checks passed.')


if __name__ == '__main__':
    inspect_sample()
    run()
