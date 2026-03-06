import os
import shutil
import unittest
from unittest.mock import patch
import sys
import io
import pytest
sys.path.insert(0, "../PDF_DOWNLOADER")
import create_download_format as cdf

###Runs once before tests
def setUpModule():
    global file_pth 
    file_pth = os.getcwd() + "/Test/Temp_tests"
    global output_file
    output_file = r"Test/Temp_tests/to_download.csv "
    global input_file
    input_file = r" GRI_2017_2020.xlsx "

###Base class for main testing stuff
class BaseTest(unittest.TestCase):

    ###Runs before every test, to make folder for storing data
    def setUp(self):
        os.mkdir(file_pth)
    
    ###Runs efter every test, to clean up any file created
    def tearDown(self):
        shutil.rmtree(file_pth)
    
    def run_script(self, args=None, expect_exit=False):

        argv = ['create_download_format.py']
        if args:
            argv += args

        def call_main():
            with patch("sys.argv", argv), \
                 patch("sys.stdout", new=io.StringIO()) as fake_stdout:
                if expect_exit:
                    # Expect SystemExit
                    try:
                        cdf.main()
                    except SystemExit:
                        pass  # swallow it, we just want stdout
                else:
                    cdf.main()
                return fake_stdout.getvalue()

        try:
            return self.run_test_fail_on_exception(call_main)
        except Exception as e:
            # Just in case run_test_fail_on_exception itself fails
            self.fail(f"Unexpected exception while running the script: {e}")

    def run_test_fail_on_exception(self, func, *args, **kwargs):

        try:
            return func(*args, **kwargs)
        except KeyError as e:
            self.fail(f"Test failed due to missing key: {e}")
        except NotImplementedError as e:
            self.fail(f"Test failed due to unimplemented feature: {e}")
        except Exception as e:
            self.fail(f"Test failed due to exception: {e}")
        except AssertionError as e:
            self.fail(f"Test faild due to AssertionError: {e} ")
        

class MainTests(BaseTest):
    ###tester om der bliver lavet en fil på det givne sted gemmen scripted
    def test_If_file_created_though_script(self):
        os.system(r"Python3 C:\Users\LineWienke\Documents\Another_PDF_downloader\PDF_downloader\create_download_format.py " + input_file + output_file)
        self.assertTrue(os.path.exists(file_pth + "/to_download.csv"))

    ### test om der bliver lavet en fil på det givne sted gennem funtionen
    def test_if_file_gets_created_with_methode(self):
        cdf.extract_download_format(input_file, output_file)
        self.assertTrue(os.path.exists(file_pth + "/to_download.csv"))

    ###Test Response hvis der mangler argumenter 
    def test_if_arguments_is_missing(self):
        with patch("sys.argv", ['create_download_format.py']), patch("sys.stdout", new=io.StringIO()) as output,  pytest.raises(SystemExit):
            cdf.main()
        result = output.getvalue()
        self.assertEqual(result, 'Not enough input arguments. Name of input file must be provided.\n')

    ###Test hvis argumenterne er byttet
    def test_if_arguments_is_switched(self):
        with patch("sys.argv", ['create_download_format.py', output_file, input_file]), patch("sys.stdout", new=io.StringIO()) as output,  pytest.raises(ValueError) as excinfo:
            cdf.main()
        with self.subTest("file created"):
            self.assertTrue(os.path.exists(file_pth + "/to_download.csv"))
        with self.subTest("error message"):
            self.assertEqual(output.getvalue(), "Input file must be a xlsx format")
        with self.subTest("Exception thown"):
            self.assertIn("Invalid input file", excinfo)


class OutputFileTests(BaseTest):

    ###Test om output filen får default navn hvis ikke parameter kun til lokation er givet 
    def test_if_output_file_gets_default_name(self):
        cdf.extract_download_format("GRI_2017_2020.xlsx", "Test/Temp_tests/")
        self.assertTrue(os.path.exists(file_pth + "/to_download.csv"))
    
    ###Test til hvis nu ikke man skriver .csv på output filen kan den stadigvæk bliver til en csv fil og om der bliver meldt fejl
    #skal nok splittes op alt efter om der bliver lavet en fejl medelse eller om den stadigvæk kan lave det til en csv
    def test_if_non_output_format(self):
        output_file = "Test/Temp_tests/to_download"
        with patch("sys.argv", ['create_download_format.py', input_file, output_file]), patch("sys.stdout", new=io.StringIO()) as output,  pytest.raises(SystemExit):
            cdf.main()
        with self.subTest("Error message"):
            self.assertIn("Not a .csv file", output.getvalue())
        with self.subTest("stil created a csv file"):
            self.assertTrue(os.path.exists(file_pth + "/to_download.csv"))

    ###Test til hvis nu ikke man skriver .xlsx på output filen kan den stadigvæk for csv
    def test_if_wrong_output_format(self):
        output_file = "Test/Temp_tests/to_download.xlsx"
        with patch("sys.argv", ['create_download_format.py', input_file, output_file]), patch("sys.stdout", new=io.StringIO()) as output,  pytest.raises(SystemExit):
            cdf.main()
        with self.subTest("Error message"):
            self.assertIn("Not a .csv file", output.getvalue())
        with self.subTest("stil created a csv file"):
            self.assertTrue(os.path.exists(file_pth + "/to_download.csv"))


    
class InputFileTests(BaseTest):

    ###Test hvis den får en fil der ikke eksistere
    def test_if_nonexisting_input_file(self):
        input_file = "File_that_dosnt_exist.xlsx "
        with patch("sys.argv", ['create_download_format.py', input_file]), patch("sys.stdout", new=io.StringIO()) as output,  pytest.raises(FileNotFoundError) as excinfo:
            cdf.main()
        self.assertIn("there isn't a file by that name in the directory", output.getvalue())

    ###Test hvis det ikke er en excel fil der gives TODO
    def test_if_input_is_not_excel(self):
        input_file = "Test/Not_An_excel_file.docx "
        with patch("sys.argv", ['create_download_format.py', input_file]), patch("sys.stdout", new=io.StringIO()) as output,  pytest.raises(FileNotFoundError) as excinfo:
            cdf.main()
        self.assertIn("Not an excel file", output.getvalue())

    ###Test hvis input excel er tom 
    def test_if_excel_is_empty(self):
        input_file = "Test/empty.xlsx "
        res = self.run_script([input_file, output_file])
        self.assertIn("Somthing is wrong with the excel file", res)
        
    ###Test hvis colonner har andet navn i excel (har ændret Pdf_URL til Pdf URLs)
    def test_if_col_has_different_name(self):
        input_file = "Test/Wrong_coloumn.xlsx"
        res = self.run_script([input_file, output_file])
        self.assertIn("coloumns dosn't match requried names in the excel file", res)
    
    ###Test hvis excel mangler en kolonne (har fjernet report_Html_Address)
    def test_if_col_is_missing(self):
        input_file = "Test/Missing_coloumn.xlsx "
        res = self.run_script([input_file, output_file])
        self.assertIn("coloumns dosn't match requried names in the excel file", res)

class ContentTests(BaseTest):
    ###Test om inholdet er korrekt TODO
    def test_if_content_is_correct(self):
        self.fail("fail")
