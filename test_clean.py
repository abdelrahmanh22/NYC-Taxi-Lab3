from taxi import clean, PICK, END
import pandas as pd

def test_rules():
    sample = pd.DataFrame({
        PICK: ['2021-01-01 10:00:00'] * 7 + ['2021-02-01 00:00:00'],
        END: ['2021-01-01 10:05:00'] * 7 + ['2021-02-01 00:01:00'],
        'fare_amount': [8, 8, -1, 0, 4, 5, 7, 2],
        'trip_distance': [2, 2, 0, 1, -2, 0, 3, 1],
        'passenger_count': pd.array([1, 1, 2, 3, 2, 1, 0, None], dtype='Int64')
    })
    original = sample.copy(deep=True)
    result, removed = clean(sample)
    pd.testing.assert_frame_equal(sample, original)
    assert result.index.tolist() == [0, 6]
    assert result.flag_zero_passengers.tolist() == [False, True]
    assert removed['Negative fare'] == removed['Zero distance'] == 1
    assert sum(removed.values()) == 6
    seen = set()
    clean(sample.iloc[:1], seen)
    assert clean(sample.iloc[1:2], seen)[1]['Duplicate after first'] == 1
    print('Passed: input unchanged, overlap, flags, February boundary, cross-chunk duplicate.')

if __name__ == '__main__':
    test_rules()
