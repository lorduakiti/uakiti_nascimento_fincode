This is the complete `turn2.py`, with step 1 included. Save it in the project root and run `python turn2.py`. I can't execute code in this chat, so it is untested.

Two points to check when you run it:

- **Sign convention in `eliminations.csv`:** the brief asks for step 1's sign presentation, but that convention can't make each entry net to zero. Eliminations are therefore shown debit positive and credit negative. The consolidated statements use step 1's presentation.
- **Expected results:** the loan is 50.0m USD at both dates, the investment and subsidiary share capital are 506.2m at 2025-12-31 (496.0m at 2024-12-31), and the eliminated intercompany sales are 110.0m. Intercompany interest is 4.0m, and intercompany dividends are 38.28m (UK01 27.4m, JP01 10.88m). Consolidated dividends should be 80.0m, equal to the external dividend.
