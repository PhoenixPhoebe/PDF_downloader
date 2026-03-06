# PDF downloading scripts
Two Python scripts for retrieving PDF files from a list of URLs stored in an excel sheet (.xlsx)
### Now with TESTS!!!

## Requirements
pandas      (for handling .xlsx and .csv)
requests    (for handling web requests)

## create_download_format.py
This is a data preprocessing script that extracts the relevant data from the .xlsx file and stores in a .csv file in a tab-separated format that is compatible with the download script (see below).

The script takes two arguments:
- Path of the input file    (required)
- Path of the output file   (optional)
The output file is placed in the current directory and is named "to_download.csv" if no path is provided.

Example of use:
python3 ./create_download_format.py GRI_2017_2020.xlsx to_download.csv

The output file has the following format:
- Col 0 = filename
- Col 1 = file address 1
- Col 2 = file address 2
- Col 3 = file address 3
- ...
The .xlsx file only provides 2 file addresses So the output file has 3 rows.
The download script can handle .csv files that contain more file addresses than that.

The data preprocessing script is hard-coded to read the file names and file addresses from the columns that are labeled:
- BRnum                 (filename)
- Pdf_URL               (file address 1)
- Report Html Address   (file address 2)

It would be smarter if the script instead read out the labels of the different columns and prompted the user to choose which ones to extract...

## download_files.py
This is a script that takes a .csv file with the aforementioned format, and attempts to retrieve a PDF file from the provided address.
It takes two arguments:
- Path of the input file            (optional)
- Path of the destination folder    (optional)
The script will by default look in the current directory for a file names "to_download.csv".
The script will by default place the downloaded files and the download status file in a new folder in the current directory called "downloaded files".

Example of use:
python3 ./download_files.py to_download.csv downloaded_files

If a folder with the provided (or the default) name does not already exist, the script will warn the user of this and ask if a new folder should be created.

The script attempts to download the PDF files using multiple threads, working on each row of the input file.
The script will only attempt to retrieve files that are not already in the destination folder (i.e, files are not overwritten).
If a PDF file with a given name does not already exist, it will attempt to retrieve a PDF file from each of the corresponding URLs.
Different errors may occur, which are logged in a file called "download_status.csv" which has the following format:
- Col 0 = filename
- Col 1 = status code

Nonnegative status code are successful, whereas the negative status code means that an error has occured.
The error codes have the following meaning:
* 0 = PDF already exists
* i (for i > 0) = PDF was successfully retrieved from the i'th URL
* -1 = Nothing useful could be retrieved from any of the provided URLs
* -2 = File sucessfully retrieved, but its content could not be recognized
* -3 = The content of retrieved file was recognized as something other than a PDF (e.g. an html webpage)
* -4 = Error 404: File could not be found
* -5 = Error 403: Request denied by server
* -6 = Request to server was not successful
* -100 = Default code (Script was interrupted before file could be processed)

The script can be interrupted safely during download with a KeyboardInterrupt (ctrl+c)
This will save the status code for the files that have been checked so far, and leave the rest of the staus codes at their default value -100

The script currently has hardcoded parameters for not attempting to re-download existsing PDFs and to suppress errors about bad SSL requests.
It may be useful to manually change these values for debugging purposes


## Testing
There is created test in the Test folder, along with some Mock files.

## What has been tested?
Tests mainly cover the create_download_format.py, with a lot of focus on checking the input and output files, since the program is structed by writing in the commandline interface, there is an enhance oppertunity for file errors.

## Changes in the original code
I only added a main() to make it easier to call

## Notes and questions for the main program
1. Lidt forvirrende med hvordan det skal køres, men giver mening efter forklaring, 
evt. i stedet lav at man bedre kan difinere excel ark, colonne mv. i stedet for at køre 2 script
Eller tilføj muligheden for at køre det ene script efter det andet, fx ved at man skal kalde en special function i download_files, hvor den så køre Create_download_format først og derefter dens egne main function
det gør det også lidt mere som det efter spurgte, men stadigvæk giver dig mulighed for at have det oppdelt så du nemt kan skifte noget af det ud
Det er også en mulighed at lave forskellige funtioner alt efter hvilket format der gives som input fil, så den kalder en funtion hvis det er xlsx og en anden hvis det er csv

2. Ville være fedt med at den kunne vise fejlende i status doc, for at man hurtigere kan se hvilke de giver

3. Et tip, lav en git ignore fil til downloaded filer og andre temp som .csv

4. Når du nu laver excempel på hvordan det skal køres, så kunne det være smart også at have diffination til input filer

5. der er ikke meget check om de filer der kommer ind i Create_download_format

6. det kan tages med i overvejelse om den fil du laver med download format, skal kunne ligges specifikke steder? speciet hvis den skal kaldes igen? eller om den måske skal slettes igen efter brug?


Otherwise a good program :)