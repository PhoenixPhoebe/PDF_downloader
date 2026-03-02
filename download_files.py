import pandas
#from urllib.request import urlretrieve
from concurrent.futures import ThreadPoolExecutor
import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning
import sys
import os


def pdf_already_exists(path, overwrite):
    if overwrite:
        return False
    else:
        if os.path.isfile(path+".pdf"):
            return True
        else:
            return False

def set_status_code(current_status,new_status):
    if new_status > current_status:
        current_status = new_status
    return current_status

def download_file(row, options):
    file_name = row[0]
    row_index = options[0]
    destination_folder = options[1]
    overwrite = options[2]

    download_status = -100 # Default value

    if pdf_already_exists(destination_folder+"/"+file_name, overwrite):
        # PDF already exists and is not to be overwritten"
        download_status = set_status_code(download_status, 0)
        return row_index, download_status
    else:
        for i in range(1,len(row)):
            url = row[i]
            if pandas.isnull(url):
                continue # Encountered a NaN. Keep going
            else:
                try:
                    response = requests.get(url, verify=False) # Requests the file
                except:
                    download_status = set_status_code(download_status, -6) # An error occured fetching the request
                    continue

                if response.status_code == 200: # Good code
                    if "content-type" in response.headers:
                        if "pdf" in response.headers["content-type"]:
                            #print("Hooray! We have found a PDF")
                            with open(destination_folder+"/"+file_name+".pdf", "wb") as file:
                                file.write(response.content)
                            download_status = i # PDF successfully downloaded from link i
                            return row_index, download_status
                        else:
                            download_status = set_status_code(download_status, -3) # File successfully retrieved, but is not a PDF
                            continue
                    else:
                        download_status = set_status_code(download_status, -2) # Connection successful, but content is formatted unexpectedly
                        continue
                
                elif response.status_code == 403:
                    download_status = set_status_code(download_status, -5)
                    continue # Error 403: Access to file denied by server
                
                elif response.status_code == 404:
                    download_status = set_status_code(download_status, -4)
                    continue # Error 404: File could not be found

        if download_status != -100:
            return row_index, download_status
        else:
            download_status = -1
            return row_index, download_status # File could not be downloaded from any source
    


def download_from_csv(input_file = "to_download.csv", destination_folder = "downloaded_files", overwrite = False, warnings = False):
    """
    IN:
    input_file: a string containing the name of a tab-separated .csv file
    destination_folder: a string containing the desired download directory
    overwrite: a bool for whether or not to overwrite files already downloaded

    OUT: downloads files from URLs in input_file to destination_folder.
    Will create now folder if one does not already exist.
    If existing output directory is already populated, files may or may not be overwritten

    input_file should have the following format:
    Col 0 = filename
    Col 1 = file address 1
    Col 2 = file address 2
    Col 3 = file address 3
    ...

    """
    if not warnings:
        requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

    df = pandas.read_csv(file_name_in, sep='\t', header=None)
    N_files = len(df)
    error_codes = [0 for i in range(N_files)]
    rows = [row[1] for row in df.iterrows()]
    options_iter = [(i,destination_folder, overwrite) for i in range(N_files)]

    output = [[df[0][i],-100] for i in range(len(df))]

    #download_file(rows[0], (0, destination_folder, True))
    files_processed = 0
    try:
        with ThreadPoolExecutor() as executor:
            for index, status_code in executor.map(download_file, rows, options_iter):
                files_processed += 1
                print(f"\rAttempting to download files: {files_processed} / {N_files}", end="")
                output[index][1] = status_code
        print("")
    except KeyboardInterrupt:
        print("Keyboard interrupt: Cancelling download prematurely")
    output_df = pandas.DataFrame(data=output, columns = ["Filename", "Status code"])
    output_df.to_csv(destination_folder+"/download_status.csv", index=False, header=False, sep="\t")




def get_yes_no():
    while True:
        input_str = input("[y/n] ")
        if input_str == 'y':
            return True
        elif input_str == 'n':
            return False
        else:
            print("Invalid input. Please try again")
            continue



def make_destination_folder(destination_folder):
    if not os.path.exists(destination_folder):
        print("Destination folder does not already exist.")
        print("Would you like to create the folder")
        if os.path.isabs(destination_folder):
            print(destination_folder)
        else:
            print(os.getcwd()+"/"+destination_folder)
        answered_yes = get_yes_no()
        if answered_yes:
            os.makedirs(destination_folder)
        else:
            quit()



if __name__ == "__main__":
    if len(sys.argv) > 1:
        file_name_in = sys.argv[1]
    else:
        file_name_in = "to_download.csv"
        print(f"Using default name for putput file: \"{file_name_in}\"")

    if len(sys.argv) > 2:
        destination_folder = sys.argv[2]
    else:
        destination_folder = "downloaded_files" # Default output file name
        print(f"Using default name for destination folder: \"{destination_folder}\"")
    
    make_destination_folder(destination_folder)


    download_from_csv(file_name_in, destination_folder, overwrite = False, warnings = False)