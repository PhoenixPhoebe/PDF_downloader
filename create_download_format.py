import pandas
import sys


def extract_download_format(file_name_in, file_name_out = "to_download.csv"):

    df = pandas.read_excel(file_name_in, sheet_name=None)
    df = df["0"]

    """
    Col 0 = filename
    Col 1 = file address 1
    Col 2 = file address 2
    Col 3 = file address 3
    ...
    """
    extracted_format = df[["BRnum", "Pdf_URL", "Report_Html_Address"]]
    extracted_format = extracted_format[0:10]
    extracted_format.to_csv(file_name_out, index=False, header=False, sep="\t")


def main():
    if len(sys.argv) > 1:
        file_name_in = sys.argv[1]
        file_name_out = "to_download.csv" # Default output file name
    else:
        print("Not enough input arguments. Name of input file must be provided.")
        quit()

    if len(sys.argv) > 2:
        file_name_out = sys.argv[2]
    else:
        file_name_out = "to_download.csv" # Default output file name
        print("Using default name for output file: \"to_download.csv\"")
    
    extract_download_format(file_name_in, file_name_out)


if __name__ == "__main__":
   main()