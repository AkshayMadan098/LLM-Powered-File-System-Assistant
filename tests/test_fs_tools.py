import os
import unittest
import tempfile
import shutil
from pathlib import Path
import fs_tools

class TestFsTools(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for safe file manipulation tests
        self.test_dir = tempfile.mkdtemp()
        self.prev_cwd = os.getcwd()
        # Change current working directory to test_dir so that relative paths work naturally
        os.chdir(self.test_dir)

    def tearDown(self):
        # Restore directory and cleanup temp files
        os.chdir(self.prev_cwd)
        shutil.rmtree(self.test_dir)

    def test_path_validation_success(self):
        # A path within current working directory should validate successfully
        path = fs_tools._validate_path("some_file.txt", allowed_root=self.test_dir)
        self.assertTrue(path.is_absolute())
        self.assertEqual(path.name, "some_file.txt")

    def test_path_validation_failure_traversal(self):
        # Path escaping root must raise PermissionError
        with self.assertRaises(PermissionError):
            fs_tools._validate_path("../outside_file.txt", allowed_root=self.test_dir)

    def test_write_and_read_file_txt(self):
        filepath = "sub_dir/candidate_profile.txt"
        test_content = "Name: Alice Smith\nSkill: Python, Go"
        
        # Test write_file creates directories and writes file
        write_res = fs_tools.write_file(filepath, test_content)
        self.assertEqual(write_res["status"], "success")
        self.assertTrue(os.path.exists(filepath))
        
        # Test read_file extracts plain text content correctly
        read_res = fs_tools.read_file(filepath)
        self.assertEqual(read_res["status"], "success")
        self.assertEqual(read_res["content"], test_content)
        self.assertEqual(read_res["metadata"]["name"], "candidate_profile.txt")
        self.assertEqual(read_res["metadata"]["extension"], ".txt")

    def test_list_files_filtering(self):
        # Create different file types
        fs_tools.write_file("cv_1.pdf", "PDF data")
        fs_tools.write_file("cv_2.docx", "DOCX data")
        fs_tools.write_file("cv_3.txt", "TXT data")
        
        # List all
        all_files = fs_tools.list_files(".")
        self.assertEqual(len(all_files), 3)
        
        # Filter by extension (case insensitive, dot optional)
        pdf_files = fs_tools.list_files(".", extension=".pdf")
        self.assertEqual(len(pdf_files), 1)
        self.assertEqual(pdf_files[0]["name"], "cv_1.pdf")
        
        pdf_files_nodot = fs_tools.list_files(".", extension="PDF")
        self.assertEqual(len(pdf_files_nodot), 1)
        self.assertEqual(pdf_files_nodot[0]["name"], "cv_1.pdf")

    def test_search_in_file_context(self):
        filepath = "resume.txt"
        content = (
            "This is a long introductory sentence in a candidate resume. "
            "The candidate has extensive Python backend experience and is looking "
            "for a role to build highly scalable microservices."
        )
        fs_tools.write_file(filepath, content)
        
        # Case insensitive search
        search_res = fs_tools.search_in_file(filepath, "python")
        self.assertEqual(search_res["status"], "success")
        self.assertEqual(search_res["match_count"], 1)
        self.assertTrue("Python" in search_res["matches"][0]["context"])

    def test_read_file_not_found(self):
        res = fs_tools.read_file("nonexistent.txt")
        self.assertEqual(res["status"], "error")
        self.assertTrue("File not found" in res["message"])

if __name__ == "__main__":
    unittest.main()
