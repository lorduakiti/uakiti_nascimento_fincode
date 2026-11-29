import sys, os; print(sys.version.split()[0], [k for k in os.environ if k.startswith("FINCODE_")])
