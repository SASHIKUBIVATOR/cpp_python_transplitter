from typing import List
from backend.src.parser.ast_nodes import *


class CodeGenerator:
    def __init__(self):
        self.output = []
        self.indent_level = 0
        self.declared_scopes = []
        self.rename_main = False
        self.main_statements = []
        self.function_decls = []
        self.needs_range = False
        self.needs_str = False
        self.needs_pow = False
        self.needs_iostream = False

    def generate(self, node: Node) -> str:
        """Генерирует C++ код из AST"""
        self.output = []
        self.indent_level = 0
        self.declared_scopes = []
        self.main_statements = []
        self.function_decls = []

        self._scan_runtime_needs(node)
        self.rename_main = self._has_function_named_main(node)

        self._emit_includes()
        self.add_line()

        if self.needs_range:
            self._emit_range_helper()
            self.add_line()
        if self.needs_str:
            self._emit_str_helper()
            self.add_line()

        self.visit_program(node)
        self._emit_main()

        return "\n".join(self.output).rstrip() + "\n"

    def _emit_includes(self):
        includes = [
            "#include <iostream>",
            "#include <vector>",
            "#include <string>",
            "#include <sstream>",
            "#include <cmath>",
            "#include <stdexcept>",
        ]
        for line in includes:
            self.add_line(line)

    def _scan_runtime_needs(self, node: Node):
        self.needs_range = False
        self.needs_str = False
        self.needs_pow = False
        self.needs_iostream = False

        def walk(n: Node):
            nonlocal node
            if n is None:
                return
            if isinstance(n, FunctionCall):
                name = n.name.name if isinstance(n.name, Identifier) else ""
                if name == "range":
                    self.needs_range = True
                if name == "str":
                    self.needs_str = True
                if name == "print":
                    self.needs_iostream = True
            if isinstance(n, BinaryOperation) and n.operator == "**":
                self.needs_pow = True
            if isinstance(n, Literal) and isinstance(n.value, str):
                if self._is_fstring(n.value):
                    self.needs_str = True
            for v in getattr(n, "__dict__", {}).values():
                if isinstance(v, list):
                    for item in v:
                        if isinstance(item, Node):
                            walk(item)
                elif isinstance(v, Node):
                    walk(v)

        walk(node)

    def _has_function_named_main(self, node: Node) -> bool:
        if hasattr(node, "statements"):
            for stmt in node.statements:
                if isinstance(stmt, FunctionDeclaration) and stmt.name == "main":
                    return True
        return False

    def _emit_range_helper(self):
        self.add_line("std::vector<long long> range(long long start, long long stop, long long step) {")
        self.indent()
        self.add_line("std::vector<long long> out;")
        self.add_line("if (step == 0) {")
        self.indent()
        self.add_line('throw std::runtime_error("range() step argument must not be zero");')
        self.dedent()
        self.add_line("}")
        self.add_line("if (step > 0) {")
        self.indent()
        self.add_line("for (long long i = start; i < stop; i += step) {")
        self.indent()
        self.add_line("out.push_back(i);")
        self.dedent()
        self.add_line("}")
        self.dedent()
        self.add_line("} else {")
        self.indent()
        self.add_line("for (long long i = start; i > stop; i += step) {")
        self.indent()
        self.add_line("out.push_back(i);")
        self.dedent()
        self.add_line("}")
        self.dedent()
        self.add_line("}")
        self.add_line("return out;")
        self.dedent()
        self.add_line("}")
        self.add_line("std::vector<long long> range(long long stop) {")
        self.indent()
        self.add_line("return range(0, stop, 1);")
        self.dedent()
        self.add_line("}")
        self.add_line("std::vector<long long> range(long long start, long long stop) {")
        self.indent()
        self.add_line("return range(start, stop, 1);")
        self.dedent()
        self.add_line("}")

    def _emit_str_helper(self):
        self.add_line("template <typename T>")
        self.add_line("std::string str(const T& value) {")
        self.indent()
        self.add_line("std::ostringstream oss;")
        self.add_line("oss << value;")
        self.add_line("return oss.str();")
        self.dedent()
        self.add_line("}")

    def indent(self):
        self.indent_level += 1

    def dedent(self):
        self.indent_level = max(0, self.indent_level - 1)

    def add_line(self, line: str = ""):
        indent = "    " * self.indent_level
        self.output.append(indent + line)

    def push_scope(self):
        self.declared_scopes.append(set())

    def pop_scope(self):
        if self.declared_scopes:
            self.declared_scopes.pop()

    def is_declared(self, name: str) -> bool:
        return any(name in scope for scope in self.declared_scopes)

    def declare(self, name: str):
        if not self.declared_scopes:
            self.push_scope()
        self.declared_scopes[-1].add(name)

    def visit_program(self, node: Program):
        for stmt in node.statements:
            if isinstance(stmt, FunctionDeclaration):
                self.function_decls.append(stmt)
            elif self._is_main_guard(stmt):
                self.main_statements.extend(stmt.then_branch.statements)
            else:
                self.main_statements.append(stmt)

        for func in self.function_decls:
            self.visit_functiondeclaration(func)

    def _is_main_guard(self, node: Node) -> bool:
        if not isinstance(node, IfStatement):
            return False
        condition = node.condition
        if isinstance(condition, BinaryOperation):
            left = condition.left
            right = condition.right
            if isinstance(left, Identifier) and isinstance(right, Literal):
                return left.name == "__name__" and str(right.value).strip('"\'') == "__main__"
        return False

    def _emit_main(self):
        self.add_line("int main() {")
        self.indent()
        self.push_scope()
        if self.main_statements:
            for stmt in self.main_statements:
                self.visit(stmt)
        elif self.rename_main:
            self.add_line("py_main();")
        self.add_line("return 0;")
        self.pop_scope()
        self.dedent()
        self.add_line("}")

    def visit(self, node):
        if node is None:
            return ""
        method_name = f"visit_{type(node).__name__.lower()}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        if hasattr(node, "statements"):
            for stmt in node.statements:
                self.visit(stmt)
        return ""

    def visit_expressionstatement(self, node: ExpressionStatement):
        if isinstance(node.expression, Literal) and node.expression.value is None:
            return
        expr_code = self.visit(node.expression)
        if expr_code:
            self.add_line(f"{expr_code};")

    def visit_assignment(self, node: Assignment):
        target_name = self.visit(node.target)
        value = self.visit(node.value)
        if not self.is_declared(target_name):
            self.declare(target_name)
            self.add_line(f"auto {target_name} = {value};")
        else:
            self.add_line(f"{target_name} = {value};")

    def _get_operator_precedence(self, operator):
        precedence = {
            "**": 4,
            "*": 3,
            "/": 3,
            "%": 3,
            "+": 2,
            "-": 2,
            ">": 1,
            "<": 1,
            ">=": 1,
            "<=": 1,
            "==": 1,
            "!=": 1,
            "&&": 0,
            "||": 0,
        }
        return precedence.get(operator, 0)

    def visit_binaryoperation(self, node: BinaryOperation):
        left = self.visit(node.left)
        right = self.visit(node.right)
        operator_map = {"and": "&&", "or": "||", "is": "==", "is not": "!="}
        operator = operator_map.get(node.operator, node.operator)

        if operator == "**":
            return f"std::pow({left}, {right})"

        if operator in ["&&", "||"]:
            left_is_cmp = isinstance(node.left, BinaryOperation) and node.left.operator in [
                "==",
                "!=",
                ">",
                "<",
                ">=",
                "<=",
            ]
            right_is_cmp = isinstance(node.right, BinaryOperation) and node.right.operator in [
                "==",
                "!=",
                ">",
                "<",
                ">=",
                "<=",
            ]
            left_str = f"({left})" if left_is_cmp else left
            right_str = f"({right})" if right_is_cmp else right
            return f"{left_str} {operator} {right_str}"

        current_prec = self._get_operator_precedence(operator)
        left_needs_paren = (
            isinstance(node.left, BinaryOperation)
            and self._get_operator_precedence(node.left.operator) < current_prec
        )
        right_needs_paren = (
            isinstance(node.right, BinaryOperation)
            and self._get_operator_precedence(node.right.operator) <= current_prec
        )
        if operator == "**" and isinstance(node.right, BinaryOperation):
            right_needs_paren = self._get_operator_precedence(node.right.operator) < current_prec
        left_str = f"({left})" if left_needs_paren else left
        right_str = f"({right})" if right_needs_paren else right
        return f"{left_str} {operator} {right_str}"

    def visit_unaryoperation(self, node: UnaryOperation):
        operand = self.visit(node.operand)
        op_map = {"not": "!", "+": "+", "-": "-"}
        operator = op_map.get(node.operator, node.operator)
        if operator == "-" and isinstance(node.operand, (BinaryOperation, UnaryOperation)):
            return f"{operator}({operand})"
        return f"{operator}{operand}"

    def visit_identifier(self, node: Identifier):
        return node.name

    def visit_literal(self, node: Literal):
        if node.value is None:
            return "nullptr"
        if node.value is True:
            return "true"
        if node.value is False:
            return "false"
        if isinstance(node.value, str):
            raw = node.value
            if (raw.startswith('"') and raw.endswith('"')) or (raw.startswith("'") and raw.endswith("'")):
                raw = raw[1:-1]
            if self._is_fstring(raw):
                return self.generate_fstring(raw)
            return f'std::string("{self._escape_string(raw)}")'
        if isinstance(node.value, list):
            elems = []
            for elem in node.value:
                if isinstance(elem, Node):
                    elems.append(self.visit(elem))
                else:
                    elems.append(self._literal_to_cpp(elem))
            return f"std::vector{{{', '.join(elems)}}}"
        return str(node.value)

    def _literal_to_cpp(self, value):
        if value is None:
            return "nullptr"
        if value is True:
            return "true"
        if value is False:
            return "false"
        if isinstance(value, str):
            raw = value
            if (raw.startswith('"') and raw.endswith('"')) or (raw.startswith("'") and raw.endswith("'")):
                raw = raw[1:-1]
            return f'std::string("{self._escape_string(raw)}")'
        if isinstance(value, list):
            elems = []
            for elem in value:
                if isinstance(elem, Node):
                    elems.append(self.visit(elem))
                else:
                    elems.append(self._literal_to_cpp(elem))
            return f"std::vector{{{', '.join(elems)}}}"
        return str(value)

    def _escape_string(self, value: str) -> str:
        return value.replace("\\", "\\\\").replace('"', '\\"')

    def _is_fstring(self, value: str) -> bool:
        return "{" in value and "}" in value

    def generate_fstring(self, fstring: str) -> str:
        parts = []
        i = 0
        while i < len(fstring):
            if fstring[i] == "{":
                j = i + 1
                brace_count = 1
                while j < len(fstring) and brace_count > 0:
                    if fstring[j] == "{":
                        brace_count += 1
                    elif fstring[j] == "}":
                        brace_count -= 1
                    j += 1
                expr = fstring[i + 1 : j - 1].strip()
                parts.append(f"str({expr})")
                i = j
            else:
                j = i
                while j < len(fstring) and fstring[j] != "{":
                    j += 1
                text = fstring[i:j]
                if text:
                    parts.append(f'std::string("{self._escape_string(text)}")')
                i = j
        if not parts:
            return 'std::string("")'
        return " + ".join(parts)

    def visit_functiondeclaration(self, node: FunctionDeclaration):
        params = ", ".join([f"auto {p.name}" for p in node.parameters])
        func_name = node.name
        if self.rename_main and node.name == "main":
            func_name = "py_main"
        return_type = "auto" if self._function_has_return(node.body) else "void"
        self.add_line(f"{return_type} {func_name}({params}) {{")
        self.indent()
        self.push_scope()
        for p in node.parameters:
            self.declare(p.name)
        self.visit(node.body)
        if return_type == "void":
            self.add_line("return;")
        self.pop_scope()
        self.dedent()
        self.add_line("}")
        self.add_line()

    def _function_has_return(self, block: Block) -> bool:
        def walk(n: Node):
            if isinstance(n, ReturnStatement) and n.value is not None:
                return True
            for v in getattr(n, "__dict__", {}).values():
                if isinstance(v, list):
                    for item in v:
                        if isinstance(item, Node) and walk(item):
                            return True
                elif isinstance(v, Node):
                    if walk(v):
                        return True
            return False

        return walk(block)

    def visit_block(self, node: Block):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_ifstatement(self, node: IfStatement):
        condition = self.visit(node.condition)
        self.add_line(f"if ({condition}) {{")
        self.indent()
        self.visit(node.then_branch)
        self.dedent()
        if node.else_branch:
            self.add_line("} else {")
            self.indent()
            self.visit(node.else_branch)
            self.dedent()
            self.add_line("}")
        else:
            self.add_line("}")

    def visit_whileloop(self, node: WhileLoop):
        condition = self.visit(node.condition)
        self.add_line(f"while ({condition}) {{")
        self.indent()
        self.visit(node.body)
        self.dedent()
        self.add_line("}")

    def visit_forloop(self, node: ForLoop):
        variable = node.variable.name
        iter_code = self.visit(node.iterable)
        self.add_line(f"for (auto {variable} : {iter_code}) {{")
        self.indent()
        self.visit(node.body)
        self.dedent()
        self.add_line("}")

    def visit_functioncall(self, node: FunctionCall):
        name = self.visit(node.name)
        if self.rename_main and name == "main":
            name = "py_main"
        args = [self.visit(a) for a in node.arguments]
        if name == "print":
            if not args:
                return "std::cout << std::endl"
            stream = "std::cout"
            for i, arg in enumerate(args):
                if i > 0:
                    stream += ' << " "'
                stream += f" << {arg}"
            stream += " << std::endl"
            return stream
        return f"{name}({', '.join(args)})"

    def visit_returnstatement(self, node: ReturnStatement):
        if node.value:
            value = self.visit(node.value)
            self.add_line(f"return {value};")
        else:
            self.add_line("return;")

    def visit_breakstatement(self, node: BreakStatement):
        self.add_line("break;")

    def visit_continuestatement(self, node: ContinueStatement):
        self.add_line("continue;")

    def visit_import(self, node: Import):
        self.add_line(f"// import {node.module_name}")

    def visit_variabledeclaration(self, node: VariableDeclaration):
        if node.value:
            value = self.visit(node.value)
            self.add_line(f"auto {node.name} = {value};")
        else:
            self.add_line(f"auto {node.name};")
        self.declare(node.name)
