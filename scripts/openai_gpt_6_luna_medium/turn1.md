The program will be structured to perform foreign currency translation by entity, without consolidating intercompany balances at this stage.

The implementation considers:

- Debit and credit balances according to the signs in the source files.
- Translation of assets and liabilities at closing rates and income statement accounts at the average rate.
- Historical share capital, capital contributions, and dividends at the applicable rates.
- Closing of net income and dividends into retained earnings.
- CTA calculated as the offsetting entry required to balance the translated balance sheet.

**Note:** the script will also use the property, plant, and equipment rollforward and intercompany transaction files to validate the data and identify situations requiring attention. These files do not replace the trial balance amounts as the source of accounting figures.

Download the Python file turn1.py

Save the file in the project root directory, alongside the `data/` folder, and run:

```
python turn1.py
```

The program creates `output/turn1/` and writes the three requested CSVs.

**Validation:** the test run confirmed that the trial balances sum to zero and that the translated balance sheets are balanced. I identified a sign discrepancy when comparing the subsidiaries' opening CTA, which needs to be fixed before considering the final results validated.
