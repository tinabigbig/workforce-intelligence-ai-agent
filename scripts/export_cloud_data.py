"""Export the exact synthetic fixture for a manually authorized BigQuery load."""
import csv
from workforce.data import rows
def main():
    with open("synthetic_workforce.csv","w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["worker_id","month","region","department","vendor","hours","rate","budget","completed","contract_end"])
        writer.writerows(rows())
if __name__=="__main__":
    main()
