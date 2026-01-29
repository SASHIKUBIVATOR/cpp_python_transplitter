import unittest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from backend.src.transpiler import Transpiler


class TestIntegration(unittest.TestCase):

    def setUp(self):
        self.transpiler = Transpiler()

    def test_hello_world(self):
        """Интеграционный тест: Hello World"""
        python_code = '''def main():
    print("Hello, World!")

if __name__ == "__main__":
    main()'''

        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("void py_main()", cpp_code)
        self.assertIn('std::cout << std::string("Hello, World!") << std::endl', cpp_code)
        self.assertIn("int main()", cpp_code)

    def test_fibonacci(self):
        """Интеграционный тест: числа Фибоначчи"""
        python_code = """def fibonacci(n):
    if n <= 1:
        return n
    else:
        return fibonacci(n-1) + fibonacci(n-2)"""

        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto fibonacci(auto n)", cpp_code)
        self.assertIn("if (n <= 1)", cpp_code)
        self.assertIn("return fibonacci(n - 1) + fibonacci(n - 2)", cpp_code)

    def test_calculator(self):
        """Интеграционный тест: простой калькулятор"""
        python_code = """def calculate(a, b, operation):
        if operation == "add":
            return a + b
        else:
            if operation == "subtract":
                return a - b
            else:
                if operation == "multiply":
                    return a * b
                else:
                    return a / b"""

        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto calculate(auto a, auto b, auto operation)", cpp_code)
        self.assertIn('if (operation == std::string("add"))', cpp_code)
        self.assertIn('operation == std::string("subtract")', cpp_code)
        self.assertIn('operation == std::string("multiply")', cpp_code)


if __name__ == "__main__":
    unittest.main()
