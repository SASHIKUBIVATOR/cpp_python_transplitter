import unittest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from backend.src.transpiler import Transpiler


class TestCodeGenerator(unittest.TestCase):

    def setUp(self):
        self.transpiler = Transpiler()

    def test_variable_assignment(self):
        """Тест генерации присваивания переменной"""
        python_code = "x = 5"
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto x = 5", cpp_code)
        self.assertIn("#include <iostream>", cpp_code)

    def test_variable_declaration_without_value(self):
        """Тест генерации объявления переменной без значения"""
        python_code = "x = None"
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto x = nullptr", cpp_code)

    def test_multiple_variables(self):
        """Тест генерации нескольких переменных"""
        python_code = """
x = 5
y = "hello"
z = True
"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto x = 5", cpp_code)
        self.assertIn('auto y = std::string("hello")', cpp_code)
        self.assertIn("auto z = true", cpp_code)

    def test_function_declaration(self):
        """Тест генерации объявления функции"""
        python_code = """def greet(name):
    return "Hello, " + name"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto greet(auto name)", cpp_code)
        self.assertIn("return", cpp_code)
        self.assertIn('std::string("Hello, ") + name', cpp_code)

    def test_function_with_multiple_parameters(self):
        """Тест генерации функции с несколькими параметрами"""
        python_code = """def calculate(a, b, c):
    return a + b * c"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto calculate(auto a, auto b, auto c)", cpp_code)
        self.assertIn("return a + b * c", cpp_code)

    def test_function_without_return(self):
        """Тест генерации функции без возвращаемого значения"""
        python_code = """def log_message(msg):
    print(msg)"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("void log_message(auto msg)", cpp_code)
        self.assertIn("std::cout << msg << std::endl", cpp_code)

    def test_if_statement(self):
        """Тест генерации условного оператора"""
        python_code = """if x > 5:
    result = "big"
else:
    result = "small" """
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("if (x > 5)", cpp_code)
        self.assertIn("else", cpp_code)
        self.assertIn('std::string("big")', cpp_code)
        self.assertIn('std::string("small")', cpp_code)

    def test_while_loop(self):
        """Тест генерации цикла while"""
        python_code = """while x < 10:
    x = x + 1"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("while (x < 10)", cpp_code)
        self.assertIn("x = x + 1", cpp_code)

    def test_while_with_break_continue(self):
        """Тест генерации while с break и continue"""
        python_code = """while True:
    if x > 10:
        break
    if x < 0:
        continue
    x = x + 1"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("while (true)", cpp_code)
        self.assertIn("break", cpp_code)
        self.assertIn("continue", cpp_code)

    def test_for_loop(self):
        """Тест генерации цикла for"""
        python_code = """for item in items:
    print(item)"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("for (auto item : items)", cpp_code)
        self.assertIn("std::cout << item << std::endl", cpp_code)

    def test_nested_for_loops(self):
        """Тест генерации вложенных циклов for"""
        python_code = """for i in range(3):
    for j in range(2):
        print(i, j)"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("for (auto i : range(3))", cpp_code)
        self.assertIn("for (auto j : range(2))", cpp_code)

    def test_binary_operations(self):
        """Тест генерации бинарных операций"""
        python_code = """result = a + b * c - d / e"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("a + b * c - d / e", cpp_code)

    def test_logical_operations(self):
        """Тест генерации логических операций"""
        python_code = """result = (a > b) and (c < d) or (e == f)"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("(a > b) && (c < d) || (e == f)", cpp_code)

    def test_unary_operations(self):
        """Тест генерации унарных операций"""
        python_code = """result = not flag
negative = -number"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("!flag", cpp_code)
        self.assertIn("-number", cpp_code)

    def test_function_calls(self):
        """Тест генерации вызовов функций"""
        python_code = """result = calculate(a, b, c)
print("Hello", name)"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("calculate(a, b, c)", cpp_code)
        self.assertIn('std::cout << std::string("Hello") << " " << name << std::endl', cpp_code)

    def test_list_literals(self):
        """Тест генерации литералов списков"""
        python_code = """numbers = [1, 2, 3, 4, 5]
names = ["Alice", "Bob", "Charlie"]"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("std::vector{1, 2, 3, 4, 5}", cpp_code)
        self.assertIn(
            'std::vector{std::string("Alice"), std::string("Bob"), std::string("Charlie")}',
            cpp_code,
        )

    def test_nested_lists(self):
        """Тест генерации вложенных списков"""
        python_code = """matrix = [[1, 2], [3, 4], [5, 6]]"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("std::vector{std::vector{1, 2}, std::vector{3, 4}, std::vector{5, 6}}", cpp_code)

    def test_boolean_literals(self):
        """Тест генерации булевых литералов"""
        python_code = """flag_true = True
flag_false = False"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("flag_true = true", cpp_code)
        self.assertIn("flag_false = false", cpp_code)

    def test_none_literal(self):
        """Тест генерации None"""
        python_code = """value = None"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("value = nullptr", cpp_code)

    def test_string_operations(self):
        """Тест генерации операций со строками"""
        python_code = '''greeting = "Hello, " + name + "!"
message = "Value: " + str(value)'''
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn('std::string("Hello, ") + name + std::string("!")', cpp_code)
        self.assertIn('std::string("Value: ") + str(value)', cpp_code)

    def test_complex_expression(self):
        """Тест генерации сложного выражения"""
        python_code = """result = (a + b) * (c - d) / (e % f) ** 2"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("(a + b) * (c - d) / std::pow(e % f, 2)", cpp_code)

    def test_multiple_statements(self):
        """Тест генерации нескольких операторов"""
        python_code = """x = 5
y = 10
z = x + y
print(z)"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto x = 5", cpp_code)
        self.assertIn("auto y = 10", cpp_code)
        self.assertIn("auto z = x + y", cpp_code)
        self.assertIn("std::cout << z << std::endl", cpp_code)

    def test_empty_function(self):
        """Тест генерации пустой функции"""
        python_code = """def empty_function():
    pass"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("void empty_function()", cpp_code)

    def test_comments_handling(self):
        """Тест обработки комментариев"""
        python_code = """# This is a comment
x = 5  # inline comment"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("auto x = 5", cpp_code)

    def test_operator_precedence(self):
        """Тест приоритета операторов"""
        python_code = """result = a + b * c ** d - e / f"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("a + b * std::pow(c, d) - e / f", cpp_code)

    def test_comparison_operators(self):
        """Тест операторов сравнения"""
        python_code = """result = (a == b) and (c != d) or (e > f) and (g < h) or (i >= j) and (k <= l)"""
        cpp_code = self.transpiler.transpile(python_code)

        self.assertIn("(a == b) && (c != d) || (e > f) && (g < h) || (i >= j) && (k <= l)", cpp_code)


if __name__ == "__main__":
    unittest.main()
