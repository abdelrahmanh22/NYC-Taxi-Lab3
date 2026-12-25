"""Print the rule owners and rationale used in the report."""
import pandas as pd
rules = [
 ('Repeat row', 'Drop later', 'Data engineering', 'Count a trip once'),
 ('Invalid time', 'Drop', 'Data engineering', 'Cannot verify timing'),
 ('Other month', 'Drop', 'Reporting team', 'January pickups only'),
 ('Reversed times', 'Drop', 'Operations', 'Negative duration'),
 ('Missing fare/miles', 'Drop', 'Analytics', 'Cannot compute rate'),
 ('Fare <= 0', 'Drop', 'Finance', 'Paid trips only'),
 ('Miles <= 0', 'Drop', 'Operations', 'No usable distance'),
 ('Zero riders', 'Flag', 'Operations', 'True count unknown'),
 ('Other missing data', 'Flag', 'Data provider', 'Preserve usable trips')
]
print(pd.DataFrame(rules, columns=['Issue','Action','Owner','Reason']).to_string(index=False))
